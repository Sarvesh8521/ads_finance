import json
import os
import datetime
from sqlalchemy.orm import joinedload
from sqlalchemy import or_, and_
from fastapi import HTTPException
from apps.invoice.models import (Estimate, EstimateItem, ReleaseOrder, AgencyService,
                                 ReleaseOrderDepartmentApproval)
from apps.user.models import User, Department
from apps.helpers.order_numbers import get_order_number_txt
from apps.helpers.date_utils import get_dt_now
from server.celery_instance import generate_io_task
from server.settings import PDF_DIRECTORY


def get_insertion_orders(user, db):
    release_orders_query = db.query(ReleaseOrder).order_by(ReleaseOrder.creation_date.desc())
    if 'read_agency_ro' in user["permissions"]:
        pass
    elif 'read_team_ro' in user["permissions"]:
        release_orders_query = release_orders_query.filter(
            or_(
                    ReleaseOrder.io_approval_by_id == user["id"],
                    ReleaseOrder.team_approval_by_id == user["id"],
                ),
            ReleaseOrder.io_approval_status == 'approved'
        )
    elif 'read_ro' in user["permissions"]:
        release_orders_query = release_orders_query.filter(
            or_(
                ReleaseOrder.created_by_id == user["id"],
                ReleaseOrder.deliverable_by == user["id"]
            ),
        )

    release_orders = release_orders_query.all()
    return release_orders


def create_insertion_order(io_data, user, db):
    vendor_obj = db.query(AgencyService).filter(AgencyService.id == io_data.vendor_id).first()
    if not vendor_obj:
        raise HTTPException(status_code=400, detail="Invalid Vendor")

    query = db.query(Estimate).join(EstimateItem).filter(
        Estimate.id == io_data.estimate_id,
        EstimateItem.id == io_data.estimate_item_id,
        EstimateItem.type == io_data.estimate_item_type
    )
    if 'read_agency_records' in user["permissions"]:
        pass
    elif 'read_team_records' in user["permissions"]:
        pass
    elif 'read_records' in user["permissions"]:
        query = query.filter(Estimate.created_by_id == user["id"])

    estimate_obj = query.options(joinedload(Estimate.estimate_items)).first()
    if not estimate_obj:
        raise HTTPException(status_code=400, detail="Estimated Not Found!!")

    if estimate_obj.po_status == "pending":
        raise HTTPException(status_code=400, detail="Po is not uploaded!!")

    estimate_item_obj = next(
        (t for t in estimate_obj.estimate_items
         if t.id == io_data.estimate_item_id and t.type == io_data.estimate_item_type),
        None
    )

    if not estimate_item_obj:
        raise HTTPException(status_code=400, detail=f"Invalid Estimate Item")

    if estimate_item_obj.type not in ['one_time', 'retainer', 'media']:
        raise HTTPException(status_code=400, detail="Invalid type for estimate")

    item_list = []
    media_amount_total = 0
    particulars = io_data.items["particulars"]
    media_cost = io_data.items["media_cost"]
    row_count = len(media_cost)
    for i in range(row_count):
        media_amount_total += media_cost[i]
        item = {
            "particulars": particulars[i],
            "media_cost": float(io_data.items["media_cost"][i]),
        }
        item_list.append(item)
    if media_amount_total > (estimate_obj.estimate_amount - estimate_obj.released_amount):
        raise HTTPException(status_code=400, detail="Release amount is greater than estimated amount")

    agency_service_name = "N/A"
    if estimate_item_obj.type == 'media':
        agency_service_name = vendor_obj.name
    elif estimate_item_obj.type == 'retainer':
        if estimate_item_obj.agency_service_name == 'Other':
            agency_service_name = estimate_item_obj.retainer_remark
        else:
            agency_service_name = estimate_item_obj.agency_service_name
    elif estimate_item_obj.type == 'one_time':
        agency_service_name = estimate_item_obj.agency_service_name
    else:
        raise HTTPException(status_code=400, detail="Bad Request..Invalid Business Type")

    estimate_obj.released_amount = estimate_obj.released_amount + media_amount_total
    estimate_item_obj.status = 'review'
    estimate_item_obj.released_by = user['id']
    item_list_json = json.dumps(item_list)
    release_order_obj = ReleaseOrder(
        order_type="insertion_order",
        vendor_id=vendor_obj.id,
        vendor_name=vendor_obj.name,
        agency_service_name=agency_service_name,
        advertiser_name=estimate_item_obj.advertiser_name,
        estimate_item_id=estimate_item_obj.id,
        estimate_id=estimate_obj.id,
        created_by_id=user["id"],
        insertion_items=item_list_json,
        release_items=item_list_json,
        insertion_amount_total = media_amount_total,
        media_amount_total = media_amount_total,
        gst_rate=18,
        io_pdf_path=os.path.join(PDF_DIRECTORY, "InsertionOrders"),
        ro_pdf_path=os.path.join(PDF_DIRECTORY, "ReleaseOrders"),
    )
    release_order_obj.io_approval_by_id = io_data.io_approval_by_id
    release_order_obj.team_approval_by_id = io_data.team_lead_id

    estimate_item_obj.release_orders.append(release_order_obj)
    dt_now = datetime.datetime.now()
    timestamp = dt_now.strftime("%d%m%y_%H%M%S")
    last_ro = (db.query(ReleaseOrder.insertion_order_number).order_by(
        ReleaseOrder.insertion_order_number.desc()).first())
    if last_ro:
        insertion_order_number = last_ro.insertion_order_number + 1
    else:
        insertion_order_number = 1

    release_order_obj.insertion_order_number = insertion_order_number
    release_order_obj.insertion_order_number_text =  get_order_number_txt('insertion_order',
                                                                        insertion_order_number, dt_now)
    db.commit()
    db.refresh(estimate_item_obj)
    db.refresh(release_order_obj)

    return release_order_obj


def get_io_for_modify(release_order_id, user, db):
    release_order_query = (
        db.query(ReleaseOrder)
            .options(
                joinedload(ReleaseOrder.estimate_item),
                joinedload(ReleaseOrder.estimate))
                .filter(
                    ReleaseOrder.id == release_order_id,
                    ReleaseOrder.io_approval_status == "pending"))
    release_order_query = release_order_query.filter(ReleaseOrder.created_by_id == user["id"])
    release_order = release_order_query.first()
    if not release_order:
        raise HTTPException(400, "IO cannot be edited.. "
                                 "Already approved by CS Head or IO does not exist")
    return release_order


def edit_insertion_order_amount(release_order_data, user, db):
    release_order_query = (
        db.query(ReleaseOrder)
        .options(
            joinedload(ReleaseOrder.estimate_item),
            joinedload(ReleaseOrder.estimate))
        .filter(
            ReleaseOrder.id == release_order_data.release_order_id,
            ReleaseOrder.io_approval_status == "pending"))
    release_order_query = release_order_query.filter(ReleaseOrder.created_by_id == user["id"])
    release_order = release_order_query.first()
    if not release_order:
        raise HTTPException(400, "IO cannot be edited.. "
                                 "Already approved by CS Head or IO does not exist")

    item_list = []
    new_media_amount_total = 0
    site_name = release_order_data.items["site_name"]
    ad_unit = release_order_data.items["ad_unit"]
    buying_type = release_order_data.items["buying_type"]
    row_count = len(site_name)
    for i in range(row_count):
        new_media_amount_total += release_order_data.items["media_cost"][i]
        item = {
            "site_name": site_name[i],
            "ad_unit": ad_unit[i],
            "buying_type": buying_type[i],
            "media_cost": float(release_order_data.items["media_cost"][i]),
        }
        item_list.append(item)

    existing_media_amount_total = release_order.insertion_amount_total
    remaining_amount = release_order.estimate.estimate_amount - release_order.estimate.released_amount
    remaining_amount = remaining_amount + existing_media_amount_total

    if remaining_amount > release_order.estimate.estimate_amount:
        raise HTTPException(status_code=400, detail="Bad Request. Release amount is greater than estimated amounth")

    if new_media_amount_total > remaining_amount:
        raise HTTPException(status_code=400, detail="Release amount is greater than estimated amount")

    release_order.estimate.released_amount = (release_order.estimate.released_amount
                                                       - existing_media_amount_total
                                                       + new_media_amount_total)
    release_order.insertion_amount_total = new_media_amount_total
    release_order.insertion_items = json.dumps(item_list)
    db.commit()
    db.refresh(release_order)
    return release_order


def get_pending_cs_approval_insertion_orders(user, db):
    insertion_order_query = db.query(ReleaseOrder).filter(ReleaseOrder.io_approval_status == 'pending')
    insertion_order_query = insertion_order_query.filter(ReleaseOrder.order_type == 'insertion_order')
    insertion_order_query = insertion_order_query.filter(ReleaseOrder.io_approval_by_id == user['id'])
    insertion_orders = insertion_order_query.all()
    return insertion_orders


def get_pending_cs_approval_insertion_order(insertion_order_id, user, db):
    insertion_order = db.query(ReleaseOrder).filter(
        ReleaseOrder.id == insertion_order_id,
        ReleaseOrder.io_approval_by_id == user['id'],
        ReleaseOrder.order_type == 'insertion_order',
        ReleaseOrder.io_approval_status == 'pending').first()
    if not insertion_order:
        raise HTTPException(status_code=404, detail="Insertion Order Not Found")
    return insertion_order


def cs_approve_release_order(approval_data, user, db):
    insertion_order = (db.query(ReleaseOrder)
        .options(joinedload(ReleaseOrder.estimate))
        .filter(
            ReleaseOrder.id == approval_data.insertion_order_id,
            ReleaseOrder.io_approval_status == 'pending').first())
    if not insertion_order:
        raise HTTPException(status_code=404, detail="Insertion Order Not Found")
    if approval_data.insertion_order_approval == 1:
        insertion_order.io_approval_status = 'approved'
        dt_now = get_dt_now()
        timestamp = dt_now.strftime("%d%m%y_%H%M%S")
        insertion_order.io_filename = f"insertion_order_{insertion_order.insertion_order_number}_{timestamp}.pdf"
    elif approval_data.insertion_order_approval == 0:
        insertion_order.io_approval_status = 'rejected'
        insertion_order.estimate.released_amount = (insertion_order.estimate.released_amount
                                                        - insertion_order.insertion_amount_total)
    insertion_order.io_approval_by_id = user['id']
    insertion_order.io_approval_date = get_dt_now()
    insertion_order.order_type = 'release_order'
    db.commit()
    db.refresh(insertion_order)
    if approval_data.insertion_order_approval == 1:
        generate_io_task.delay(insertion_order.id)
    return insertion_order


async def download_insertion_order(insertion_order_id: int, db, user: dict):
    insertion_order_query = db.query(ReleaseOrder).filter(ReleaseOrder.id == insertion_order_id)
    insertion_order = insertion_order_query.first()
    if not insertion_order:
        raise HTTPException(status_code=404, detail="Insertion Order not found.")
    
    if insertion_order.io_approval_status == 'pending':
        raise HTTPException(status_code=400, detail="Insertion Order is still pending and cannot be downloaded.")
        
    if not insertion_order.insertion_order_number_text:
        raise HTTPException(
            400,
            "Insertion Order has no IO number yet."
        )

    upload_dir: str = insertion_order.io_pdf_path
    filename: str = insertion_order.io_filename
    if not filename:
        raise HTTPException(status_code=404, detail="PDF filename not found in database.")
        
    pdf_filepath: str = os.path.join(upload_dir, filename)

    from apps.helpers.download_helpers import wait_for_file
    from fastapi.responses import StreamingResponse
    file_ready = await wait_for_file(pdf_filepath)
    if not file_ready:
        raise HTTPException(status_code=404, detail="PDF file missing from disk.")
    return StreamingResponse(open(pdf_filepath, mode="rb"), media_type="application/pdf",
                             headers={"Content-Disposition": f'inline; filename="{filename}"'})
