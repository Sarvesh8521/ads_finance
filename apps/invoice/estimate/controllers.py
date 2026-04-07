import os
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy import func
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload
from datetime import datetime
from apps.invoice.models import Estimate, EstimateItem, Advertiser, AgencyService
from apps.helpers.download_helpers import wait_for_file
from apps.invoice.estimate.services import approve_estimate_object, create_estimate_items
from server.celery_instance import generate_estimate_task
from apps.helpers.currency_utils import micros, de_micros, de_scale
from server.settings import PDF_DIRECTORY, PAGINATION_MODE


def get_estimates(user, db, advertiser_id=None, mode=None, page_no=None, page_size=None):
    estimates_query = db.query(Estimate).options(joinedload(Estimate.advertiser))

    if 'read_agency_records' in user["permissions"]:
        pass
    elif 'read_team_records' in user["permissions"]:
        estimates_query = estimates_query.filter(Estimate.approval_by_id == user["id"])
    elif 'read_records' in user["permissions"]:
        estimates_query = estimates_query.filter(Estimate.created_by_id == user["id"])

    if mode == 'upload_purchase_orders':
        estimates_query = estimates_query.filter(Estimate.status == "approved",Estimate.po_status == 'pending')

    if advertiser_id:
        estimates_query = estimates_query.filter(Estimate.advertiser_id == advertiser_id)

    if page_no and page_size and PAGINATION_MODE:
        total_count = estimates_query.with_entities(func.count()).scalar()
        offset = (page_no - 1) * page_size
        estimates = (estimates_query
            .order_by(Estimate.creation_date.desc())
            .offset(offset)
            .limit(page_size)
            .all()
        )
        return estimates, total_count
    estimates = (
        estimates_query
        .order_by(Estimate.creation_date.desc())
        .all()
    )

    return estimates, len(estimates)


def get_estimate(estimate_id, user, db):
    estimates_query = db.query(Estimate).options(
        joinedload(Estimate.estimate_items),
        joinedload(Estimate.advertiser)
    )

    if 'read_agency_records' in user["permissions"]:
        estimates_query = estimates_query.filter(Estimate.id == estimate_id)
    elif 'read_team_records' in user["permissions"]:
        estimates_query = estimates_query.filter(Estimate.id == estimate_id, Estimate.approval_by_id == user["id"])
    elif 'read_records' in user["permissions"]:
        estimates_query = estimates_query.filter(Estimate.id == estimate_id, Estimate.created_by_id == user["id"])

    estimate = estimates_query.first()
    if not estimate:
        raise HTTPException(status_code=404, detail="Record Not found")
    return estimate


def create_estimate(estimate, user, db):
    advertiser_id = estimate.advertiser_id
    advertiser = db.query(Advertiser).filter(Advertiser.id == advertiser_id).first()
    if not advertiser:
        raise HTTPException(status_code=400, detail="Bad Request")

    create_estimate_items_response =  create_estimate_items(estimate, advertiser, db)
    item_list = create_estimate_items_response[0]
    estimate_total_micros = create_estimate_items_response[1]
    fee_total_micros = create_estimate_items_response[2]

    estimate_obj = Estimate(created_by_id=user["id"])
    estimate_obj.status = "pending"
    estimate_obj.business_estimate_item_type = estimate.business_estimate_item_type
    estimate_obj.advertiser = advertiser
    estimate_obj.approval_by_id = estimate.approval_by_id
    estimate_obj.campaign_name = estimate.campaign_name
    estimate_obj.campaign_start_date = estimate.campaign_start_date
    estimate_obj.campaign_end_date = estimate.campaign_end_date
    estimate_obj.estimate_items = item_list
    estimate_total = de_micros(estimate_total_micros)
    fee_total = de_micros(fee_total_micros)
    estimate_obj.estimate_amount = estimate_total
    estimate_obj.agency_fee = fee_total
    gross_total_micros = estimate_total_micros + fee_total_micros
    estimate_obj.gross_total = de_micros(gross_total_micros)

    gst_rate_micros = micros(18)
    gst_amount_micros = de_scale(int(gross_total_micros * gst_rate_micros / 100))
    net_total_micros = gross_total_micros + gst_amount_micros
    estimate_obj.gst_amount = de_micros(gst_amount_micros)
    estimate_obj.net_total = de_micros(net_total_micros)

    db.add(estimate_obj)
    db.commit()
    db.refresh(estimate_obj)
    return estimate_obj


def approve_estimate(estimate_id, user, db):
    if not 'approve_estimate' in user["permissions"]:
        raise HTTPException(status_code=403, detail="Permission denied")

    estimate_obj = db.query(Estimate).filter(Estimate.id == estimate_id, Estimate.approval_by_id == user["id"]).first()
    if not estimate_obj:
        raise HTTPException(status_code=404, detail="Estimate not found")
    if estimate_obj.status == "approved":
        raise HTTPException(status_code=400, detail="Already approved")

    estimate_obj = approve_estimate_object(estimate_obj, user, db)
    db.commit()
    db.refresh(estimate_obj)
    generate_estimate_task.delay(estimate_obj.id)
    return estimate_obj


def reject_estimate(estimate_id, user, db):
    estimate_obj = db.query(Estimate).filter(Estimate.id == estimate_id).first()
    if not estimate_obj:
        raise HTTPException(status_code=404, detail="Estimate not found")
    if user["role"] == "Team Lead":
        if estimate_obj.approval_by_id != user["id"]:
            raise HTTPException(status_code=403, detail="You are not allowed to reject this estimate")
    if user["role"] not in ["Admin", "Team Lead", "Finance"]:
        raise HTTPException(status_code=403, detail="Permission denied")

    if estimate_obj.status == "approved":
        raise HTTPException(status_code=400, detail="Cannot reject approved estimate")
    estimate_obj.status = "rejected"
    db.commit()
    db.refresh(estimate_obj)
    return estimate_obj


def delete_estimate(estimate_id, user, db):
    # make is_deleted = True
    raise NotImplementedError


def get_pending_estimates(user, db):
    if user["role"] not in ["Admin", "Team Lead", "Finance"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    estimates = db.query(Estimate).filter(Estimate.status == "pending")
    if user["role"] == "Team Lead":
        estimates = estimates.filter(Estimate.approval_by_id == user["id"])
    return estimates.all()


async def download_estimate_pdf(estimate_id: int, db):
    estimate = db.query(Estimate).filter(Estimate.id == estimate_id).first()
    if not estimate:
        raise HTTPException(status_code=404, detail="Estimate not found.")
    if estimate.status != "approved":
        raise HTTPException(status_code=404, detail="Estimate not found.")
    estimate_pdf_path: str = estimate.pdf_path
    estimate_filename: str = estimate.filename
    os.makedirs(estimate.pdf_path, exist_ok=True)
    pdf_filepath = os.path.join(estimate_pdf_path, estimate_filename)
    print({"pdf_filepath": pdf_filepath, "filename": estimate.filename})
    file_ready = await wait_for_file(pdf_filepath)
    if not file_ready:
        raise HTTPException(status_code=404, detail="PDF file missing from disk.")
    return StreamingResponse(open(pdf_filepath, mode="rb"), media_type="application/pdf",
                             headers={"Content-Disposition": f'inline; filename="{estimate.filename}"'})


def get_estimate_ids(user, db):
    estimates_query = db.query(Estimate.id, Estimate.estimate_number_text)
    if 'read_agency_records' in user["permissions"]:
        pass
        
    elif 'read_team_records' in user["permissions"]:
        pass
    elif 'read_records' in user["permissions"]:
        estimates_query = estimates_query.filter(Estimate.created_by_id == user["id"])

    estimate_obj = estimates_query.all()

    if not estimate_obj:
        return []
    else:
        return estimate_obj


def edit_estimate(estimate_data, user, db):
    advertiser_id = estimate_data.advertiser_id
    advertiser = db.query(Advertiser).filter(Advertiser.id == advertiser_id).first()
    if not advertiser:
        raise HTTPException(status_code=400, detail="Bad Request")

    estimate_obj = (
        db.query(Estimate)
            .options(joinedload(Estimate.estimate_items))
            .filter(
                Estimate.id == estimate_data.estimate_id,
                Estimate.created_by_id == user["id"],
                Estimate.po_status == 'pending')
            .first()
    )
    if not estimate_obj:
        raise HTTPException(status_code=404, detail="Estimate cannot be edited as PO is already uploaded.")
    estimate_obj.estimate_items.clear()
    create_estimate_items_response = create_estimate_items(estimate_data, advertiser, db)
    item_list = create_estimate_items_response[0]
    estimate_total_micros = create_estimate_items_response[1]
    fee_total_micros = create_estimate_items_response[2]

    estimate_obj.business_estimate_item_type = estimate_data.business_estimate_item_type
    estimate_obj.advertiser = advertiser
    estimate_obj.approval_by_id = estimate_data.approval_by_id
    estimate_obj.campaign_name = estimate_data.campaign_name
    estimate_obj.campaign_start_date = estimate_data.campaign_start_date
    estimate_obj.campaign_end_date = estimate_data.campaign_end_date
    estimate_obj.estimate_items = item_list
    estimate_total = de_micros(estimate_total_micros)
    fee_total = de_micros(fee_total_micros)
    estimate_obj.estimate_amount = estimate_total
    estimate_obj.agency_fee = fee_total
    gross_total_micros = estimate_total_micros + fee_total_micros
    estimate_obj.gross_total = de_micros(gross_total_micros)

    gst_rate_micros = micros(18)
    gst_amount_micros = de_scale(int(gross_total_micros * gst_rate_micros / 100))
    net_total_micros = gross_total_micros + gst_amount_micros
    estimate_obj.gst_amount = de_micros(gst_amount_micros)
    estimate_obj.net_total = de_micros(net_total_micros)

    db.add(estimate_obj)
    db.commit()
    db.refresh(estimate_obj)
    if estimate_obj.status == "approved":
        generate_estimate_task.delay(estimate_obj.id)
    return estimate_obj


def get_approved_estimates(user, db):
    query = db.query(Estimate).filter(Estimate.status == "approved")

    if user["role"] == "Team Lead":
       query = query.filter(Estimate.approval_by_id == user["id"])

    return query.order_by(Estimate.approval_date.desc()).all()


def get_rejected_estimates(user, db):
    query = db.query(Estimate).filter(Estimate.status == "rejected")

    if user["role"] == "Team Lead":
        query = query.filter(Estimate.approval_by_id == user["id"])

    return query.order_by(Estimate.creation_date.desc()).all()