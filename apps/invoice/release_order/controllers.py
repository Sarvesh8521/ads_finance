import json
import os
import datetime
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from sqlalchemy import or_
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from apps.invoice.models import (Estimate, Transaction, Advertiser, ReleaseOrder, AgencyService,
                                 ReleaseOrderDepartmentApproval)
from apps.user.models import User
from apps.helpers.download_helpers import wait_for_file
from apps.helpers.order_numbers import get_order_number_txt
from apps.user.team import controllers as team_controllers
from server.celery_instance import generate_ro_task
from server.settings import PDF_DIRECTORY
from sqlalchemy import desc


def get_release_orders(user, db):
    release_orders_query = db.query(ReleaseOrder).order_by(ReleaseOrder.creation_date.desc())
    if 'read_agency_ro' in user["permissions"]:
        release_orders_query = release_orders_query.filter(ReleaseOrder.order_type == "release_order")
    elif 'read_team_ro' in user["permissions"]:
        release_orders_query = release_orders_query.filter(
            or_(
                ReleaseOrder.team_approval_by_id == user["id"],
                ReleaseOrder.cs_head_approval_by_id == user["id"]
            ),
            ReleaseOrder.order_type == "release_order",
        )
    elif 'read_ro' in user["permissions"]:
        release_orders_query = release_orders_query.filter(
            or_(
                ReleaseOrder.created_by == user["id"],
                ReleaseOrder.deliverable_by == user["id"]
            ),
            ReleaseOrder.order_type == "release_order",
        )

    release_orders = release_orders_query.all()
    return release_orders

def team_approve_release_order(approval_data, user, db):
    if approval_data.release_order_approval == 1:
        release_order_query = db.query(ReleaseOrder).options(
            joinedload(ReleaseOrder.transaction)).filter(ReleaseOrder.id == approval_data.release_order_id)
    elif approval_data.release_order_approval == 0:
        release_order_query = db.query(ReleaseOrder).options(
            joinedload(ReleaseOrder.transaction),
            joinedload(ReleaseOrder.estimate)).filter(ReleaseOrder.id == approval_data.release_order_id)
    else:
        raise HTTPException(status_code=400, detail="Bad Request")

    if 'read_agency_ro' in user["permissions"]:
        pass
    elif 'read_team_ro' in user["permissions"]:
        pass
    elif 'read_ro' in user["permissions"]:
        release_order_query = release_order_query.filter(ReleaseOrder.created_by == user["id"])
    release_order_query = release_order_query.filter(ReleaseOrder.cs_head_approval_status == "approved")
    release_order = release_order_query.first()

    if not (release_order.team_approval_by_id == user['id'] or
            'finance_approve_release_order' in user['permissions']):
        raise HTTPException(status_code=400, detail="Insufficient permissions to approve release amount")

    if not release_order:
        raise HTTPException(status_code=400, detail="RO NOT FOUND")
    if release_order.team_approval_status != 'pending':
        raise HTTPException(status_code=400, detail="RO was already approved/rejected")

    if approval_data.release_order_approval == 1:
        release_order.team_approval_status = 'approved'
    elif approval_data.release_order_approval == 0:
        release_order.team_approval_status = 'rejected'
        release_order.estimate.released_amount = (release_order.estimate.released_amount
                                                           - release_order.media_amount_total)
    else:
        raise HTTPException(status_code=400, detail="Bad Request")

    item_list = []
    media_amount_total = 0
    site_name = approval_data.items["site_name"]
    ad_unit = approval_data.items["ad_unit"]
    buying_type = approval_data.items["buying_type"]
    row_count = len(site_name)
    for i in range(row_count):
        media_amount_total += approval_data.items["media_cost"][i]
        item = {
            "site_name": site_name[i],
            "ad_unit": ad_unit[i],
            "buying_type": buying_type[i],
            "media_cost": float(approval_data.items["media_cost"][i]),
        }
        item_list.append(item)

    if media_amount_total > release_order.insertion_amount_total:
        raise HTTPException(status_code=400, detail="Release Amount cannot be greater than the amount in IO.")

    release_order.team_approved_by = user['id']
    release_order.media_amount_total = media_amount_total
    release_order.order_type = 'release_order'
    release_order.release_items = json.dumps(item_list)
    release_order.deliverable_by = approval_data.deliverable_by
    db.commit()
    db.refresh(release_order)
    return release_order


def finance_approve_release_order(approval_data, user, db):
    if approval_data.release_order_approval == 1:
        release_order_query = db.query(ReleaseOrder).options(
            joinedload(ReleaseOrder.transaction)).filter(ReleaseOrder.id == approval_data.release_order_id)
    elif approval_data.release_order_approval == 0:
        release_order_query = db.query(ReleaseOrder).options(
            joinedload(ReleaseOrder.transaction),
            joinedload(ReleaseOrder.estimate)).filter(ReleaseOrder.id == approval_data.release_order_id)
    else:
        raise HTTPException(status_code=400, detail="Bad Request")

    if 'read_agency_ro' in user["permissions"]:
        pass
    elif 'read_team_ro' in user["permissions"]:
        pass
    elif 'read_ro' in user["permissions"]:
        release_order_query = release_order_query.filter(ReleaseOrder.created_by == user["id"])
    release_order = release_order_query.first()
    if not ('finance_approve_release_order' in user['permissions']):
        raise HTTPException(status_code=400, detail="Insufficient permissions to approve release amount")

    if not release_order:
        raise HTTPException(status_code=400, detail="RO NOT FOUND")
    if release_order.finance_approval_status != 'pending':
        raise HTTPException(status_code=400, detail="RO was already approved/rejected by Finance")
    if release_order.team_approval_status == 'pending':
        raise HTTPException(status_code=400, detail="Team Leader Approval for RO is pending")

    if approval_data.release_order_approval == 1:
        release_order.finance_approval_status = 'approved'
        release_order.vendor_payment_status = 'unpaid'
    elif approval_data.release_order_approval == 0:
        release_order.finance_approval_status = 'rejected'
        release_order.estimate.released_amount = (release_order.estimate.released_amount
                                                           - release_order.media_amount_total)
    else:
        raise HTTPException(status_code=400, detail="Bad Request")

    release_order.finance_approval_by = user['id']
    dt_now = datetime.datetime.now()
    timestamp = dt_now.strftime("%d%m%y_%H%M%S")
    last_ro = (
        db.query(ReleaseOrder.release_order_number)
        .filter(ReleaseOrder.release_order_number.isnot(None))
        .order_by(desc(ReleaseOrder.release_order_number))
        .first()
    )
    if last_ro:
        release_order_number = last_ro.release_order_number + 1
    else:
        release_order_number = 1

    release_order.release_order_number = release_order_number
    release_order.release_order_number_text = get_order_number_txt('release_order',
                                                                   release_order_number, dt_now)
    release_order.filename = f"release_order_{release_order_number}_{timestamp}.pdf"
    db.commit()
    db.refresh(release_order)
    generate_ro_task.delay(release_order.id)
    return release_order


def get_pending_team_approval_release_orders(user, db):
    release_orders_query = db.query(ReleaseOrder).order_by(ReleaseOrder.creation_date.desc())
    release_orders_query = release_orders_query.filter(ReleaseOrder.team_approval_status == "pending")
    if not 'admin_approve_release_amount' in user['permissions']:
        release_orders_query = release_orders_query.filter(ReleaseOrder.team_approval_by_id == user["id"])
    release_orders_query = release_orders_query.filter(ReleaseOrder.cs_head_approval_status == "approved")

    release_orders = release_orders_query.all()
    return release_orders


def get_pending_finance_approval_release_orders(user, db):
    release_orders_query = db.query(ReleaseOrder).order_by(ReleaseOrder.creation_date.desc())
    release_orders_query = release_orders_query.filter(ReleaseOrder.team_approval_status == "approved",
                                                       ReleaseOrder.finance_approval_status == "pending")
    if 'read_agency_ro' in user["permissions"]:
        pass
    elif 'read_team_ro' in user["permissions"]:
        pass
    elif 'read_ro' in user["permissions"]:
        release_orders_query = release_orders_query.filter(ReleaseOrder.created_by == user["id"])

    release_orders = release_orders_query.all()
    return release_orders


def get_pending_team_approval_release_order(release_order_id, team_member_role_id, user, db):
    release_order_query = db.query(ReleaseOrder).filter(ReleaseOrder.id == release_order_id,
                                                        ReleaseOrder.team_approval_status == "pending")
    if not 'admin_approve_release_amount' in user['permissions']:
        release_order_query = release_order_query.filter(ReleaseOrder.team_approval_by_id == user["id"])
    release_order_query = release_order_query.filter(ReleaseOrder.cs_head_approval_status == "approved")
    release_order = release_order_query.first()
    if not release_order:
        raise HTTPException(status_code=400, detail="RO is already approved/rejected by team leader or "
                                                    "RO not assigned to team leader.")
    deliverable_by_users = db.query(User.id, User.name).filter(User.role_id == team_member_role_id).all()
    return {"release_order": release_order, "deliverable_by_users": deliverable_by_users}


def get_pending_finance_approval_release_order(release_order_id, user, db):
    release_order_query = db.query(ReleaseOrder).filter(ReleaseOrder.id == release_order_id,
                                                        ReleaseOrder.team_approval_status == "approved",
                                                        ReleaseOrder.finance_approval_status == "pending"
                                                        )
    release_order = release_order_query.first()
    return release_order


def get_pending_team_approval_release_order_with_related_transaction(release_order_id, user, db):
    release_order_query = db.query(ReleaseOrder).options(
        joinedload(ReleaseOrder.transaction),
        joinedload(ReleaseOrder.estimate)).filter(ReleaseOrder.id == release_order_id,
                                                     ReleaseOrder.team_approval_status == "pending")
    if 'read_agency_ro' in user["permissions"]:
        pass
    elif 'read_team_ro' in user["permissions"]:
        pass
    elif 'read_ro' in user["permissions"]:
        release_order_query = release_order_query.filter(ReleaseOrder.created_by == user["id"])
    release_order = release_order_query.first()
    return release_order


def get_release_order_pending_payments(user, db):
    release_orders_query = db.query(ReleaseOrder).order_by(ReleaseOrder.creation_date.desc())
    release_orders_query = release_orders_query.filter(
        ReleaseOrder.vendor_payment_status == "unpaid", ReleaseOrder.finance_approval_status == "approved")
    if 'read_agency_ro' in user["permissions"]:
        pass
    elif 'read_team_ro' in user["permissions"]:
        pass
    elif 'read_ro' in user["permissions"]:
        release_orders_query = release_orders_query.filter(ReleaseOrder.created_by == user["id"])
    release_orders = release_orders_query.all()
    return release_orders


def update_release_order_payment(release_order_id, user, db):
    release_orders_query = db.query(ReleaseOrder).filter(ReleaseOrder.id == release_order_id)
    if 'read_agency_ro' in user["permissions"]:
        pass
    elif 'read_team_ro' in user["permissions"]:
        pass
    elif 'read_ro' in user["permissions"]:
        release_orders_query = release_orders_query.filter(ReleaseOrder.created_by == user["id"])
    release_order = release_orders_query.first()
    if not release_order:
        raise HTTPException(status_code=400, detail="RO NOT FOUND")
    if release_order.vendor_payment_status in 'NA':
        raise HTTPException(status_code=400, detail="RO was not approved")
    if release_order.vendor_payment_status in 'paid':
        raise HTTPException(status_code=400, detail="RO was already marked as paid")

    release_order.vendor_payment_status = 'paid'
    release_order.payment_status_updated_by = user['id']
    db.commit()
    db.refresh(release_order)
    return release_order


def get_ro_for_modify(release_order_id, user, db):
    release_order_query = (
        db.query(ReleaseOrder)
            .options(
                joinedload(ReleaseOrder.transaction),
                joinedload(ReleaseOrder.estimate))
                .filter(
                    ReleaseOrder.id == release_order_id,
                    ReleaseOrder.order_type == 'release_order',
                    ReleaseOrder.team_approval_status == 'approved',
                    ReleaseOrder.finance_approval_status == "pending"))
    release_order_query = release_order_query.filter(ReleaseOrder.team_approval_by_id == user["id"])
    release_order = release_order_query.first()
    if not release_order:
        raise HTTPException(400, "RO cannot be edited.. "
                                 "Already approved by Finance or RO does not exist")
    return release_order


def edit_release_order_amount(release_order_data, user, db):
    release_order_query = (
        db.query(ReleaseOrder)
        .options(
            joinedload(ReleaseOrder.transaction),
            joinedload(ReleaseOrder.estimate))
        .filter(
            ReleaseOrder.id == release_order_data.release_order_id,
            ReleaseOrder.order_type == 'release_order',
            ReleaseOrder.team_approval_status == 'approved',
            ReleaseOrder.finance_approval_status == "pending"))
    release_order_query = release_order_query.filter(ReleaseOrder.team_approval_by_id == user["id"])
    release_order = release_order_query.first()
    if not release_order:
        raise HTTPException(400, "RO cannot be edited.. "
                                 "Already approved by Finance or RO does not exist")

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

    existing_media_amount_total = release_order.media_amount_total
    remaining_amount = release_order.insertion_amount_total - release_order.media_amount_total
    remaining_amount = remaining_amount + existing_media_amount_total

    if remaining_amount > release_order.insertion_amount_total:
        raise HTTPException(status_code=400, detail="Bad Request. Release amount is greater than insertion budget")

    if new_media_amount_total > remaining_amount:
        raise HTTPException(status_code=400, detail="Release amount is greater than insertion budget")

    release_order.estimate.released_amount = (release_order.estimate.released_amount
                                                       - existing_media_amount_total
                                                       + new_media_amount_total)
    release_order.media_amount_total = new_media_amount_total
    release_order.release_items = json.dumps(item_list)
    db.commit()
    db.refresh(release_order)
    return release_order


async def download_release_order(release_order_id: int, db: Session, user: dict):
    release_order_query = db.query(ReleaseOrder).filter(ReleaseOrder.id == release_order_id)
    if 'read_agency_ro' in user["permissions"]:
        pass
    elif 'read_team_ro' in user["permissions"]:
        pass
    elif 'read_ro' in user["permissions"]:
        release_order_query = release_order_query.filter(ReleaseOrder.created_by == user["id"])

    release_order = release_order_query.first()
    if not release_order:
        raise HTTPException(status_code=404, detail="RO not found.")
    if (release_order.finance_approval_status == 'pending' and
        "download_unapproved_release_order" not in user["permissions"]):
        raise HTTPException(status_code=404, detail="RO is still pending and cannot be downloaded.")
    

    if not release_order.release_order_number_text:
        raise HTTPException(
            400,
            "Release Order has no RO number yet. It must be approved by Finance first"
        )

    upload_dir: str = release_order.pdf_path
    filename: str = release_order.filename
    pdf_filepath: str = os.path.join(upload_dir, filename)

    print({"pdf_filepath": pdf_filepath, "filename": release_order.filename})
    file_ready = await wait_for_file(pdf_filepath)
    if not file_ready:
        raise HTTPException(status_code=404, detail="PDF file missing from disk.")
    return StreamingResponse(open(pdf_filepath, mode="rb"), media_type="application/pdf",
                             headers={"Content-Disposition": f'inline; filename="{filename}"'})


def create_release_order_form(release_order_id, team_member_role_id, user, db):
    release_order_query = db.query(ReleaseOrder).filter(ReleaseOrder.id == release_order_id,
                                                        ReleaseOrder.team_approval_status == "pending")
    release_order_query = release_order_query.filter(ReleaseOrder.order_type == "insertion_order")
    if not 'create_release_order' in user['permissions']:
        release_order_query = release_order_query.filter(ReleaseOrder.created_by == user["id"])
    release_order_query = release_order_query.filter(ReleaseOrder.cs_head_approval_status == "approved")
    release_order = release_order_query.first()
    if not release_order:
        raise HTTPException(
            status_code=400,
            detail="Request Failed\n"
                   "Possibly due to one of the reasons below\n"
                   "1. IO is not created by User\n"
                   "2. IO is not approved\n"
                   "3. RO is already generated"
        )

    team_lead_ids = team_controllers.get_team_leads(db)
    return {"release_order": release_order, "team_lead_ids": team_lead_ids}


def generate_release_order(ro_data, user, db):
    release_order_query = db.query(ReleaseOrder).options(
        joinedload(ReleaseOrder.transaction),
        joinedload(ReleaseOrder.estimate)).filter(ReleaseOrder.id == ro_data.release_order_id)
    release_order_query = release_order_query.filter(ReleaseOrder.created_by == user["id"])
    release_order_query = release_order_query.filter(ReleaseOrder.cs_head_approval_status == "approved")
    release_order_query = release_order_query.filter(ReleaseOrder.order_type == "insertion_order")
    release_order = release_order_query.first()

    item_list = []
    media_amount_total = 0
    site_name = ro_data.items["site_name"]
    ad_unit = ro_data.items["ad_unit"]
    buying_type = ro_data.items["buying_type"]
    row_count = len(site_name)
    for i in range(row_count):
        media_amount_total += ro_data.items["media_cost"][i]
        item = {
            "site_name": site_name[i],
            "ad_unit": ad_unit[i],
            "buying_type": buying_type[i],
            "media_cost": float(ro_data.items["media_cost"][i]),
        }
        item_list.append(item)

    if media_amount_total > release_order.insertion_amount_total:
        raise HTTPException(status_code=400, detail="Release Amount cannot be greater than the amount in IO.")

    release_order.team_approval_by_id = ro_data.team_lead_id
    release_order.media_amount_total = media_amount_total
    release_order.order_type = 'release_order'
    release_order.release_items = json.dumps(item_list)
    db.commit()
    db.refresh(release_order)
    return release_order

