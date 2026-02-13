import datetime, os
from fastapi import HTTPException
from apps.helpers.currency_utils import micros, de_micros, de_scale
from apps.invoice.models import Estimate, AgencyService, EstimateItem
from server.settings import PDF_DIRECTORY


def approve_estimate_object(estimate_obj, user, db):
    dt_now = datetime.datetime.now()
    timestamp = dt_now.strftime("%d%m%y_%H%M%S")
    estimate_obj.approval_date = dt_now
    estimate_obj.status = "approved"
    estimate_obj.approved_by=user["id"]
    last_approved_estimate = (db.query(Estimate.estimate_number).filter(Estimate.status == "approved")
                              .order_by(Estimate.estimate_number.desc()).first())
    if last_approved_estimate:
        estimate_number = last_approved_estimate.estimate_number + 1
    else:
        estimate_number = 1

    estimate_obj.estimate_number = estimate_number
    estimate_obj.estimate_number_text = f"ADS/EST/{dt_now.year}/{estimate_number:04d}"
    estimate_obj.filename = f"estimate_{estimate_obj.estimate_number}_{timestamp}.pdf"
    estimate_obj.pdf_path = os.path.join(PDF_DIRECTORY, "Estimates")
    return estimate_obj


def create_estimate_items(estimate, advertiser, db):
    item_list = []
    estimate_total_micros = 0
    fee_total_micros = 0
    items = estimate.estimate_items
    if estimate.business_estimate_item_type == 'media':
        platform_ids = items["platform_id"]
        platform_objects = db.query(AgencyService).filter(AgencyService.id.in_(platform_ids)).all()
        platform_lookup = {obj.id: obj for obj in platform_objects}
        for i, platform_id in enumerate(platform_ids):
            release_amount_micros = micros(items["release_amount"][i])
            fee_percentage_micros = micros(items["fee_percentage"][i])
            fee_fixed_micros = micros(items["fee_fixed"][i])
            if items["fee_percentage"][i] > 0 and items["fee_fixed"][i] > 0:
                raise HTTPException(status_code=400, detail="Estimate was not created, "
                                                            "due to invalid Agency Fee inputs")
            fee_percentage_amount_micros = de_scale(int(fee_percentage_micros * release_amount_micros / 100))
            fee_micros = fee_percentage_amount_micros + fee_fixed_micros
            estimate_total_micros += release_amount_micros
            fee_total_micros += fee_micros
            item = EstimateItem(
                agency_service_id=platform_id,
                agency_service_name=platform_lookup[platform_id].name,
                advertiser_name=advertiser.name,
                type="media",
                estimate_amount=items["release_amount"][i],
                media_agency_fee_percentage=items["fee_percentage"][i],
                media_agency_fee_fixed=items["fee_fixed"][i],
                media_agency_fee=de_micros(fee_micros),
                media_hidden_platform_estimate_flag=platform_lookup[platform_id].media_hidden_platform_estimate_flag,
            )
            item_list.append(item)

    elif estimate.business_estimate_item_type == 'retainer':
        row_count = len(items["retainer_id"])
        platform_ids = items["retainer_id"]
        platform_objects = db.query(AgencyService).filter(AgencyService.id.in_(platform_ids)).all()
        platform_lookup = {obj.id: obj for obj in platform_objects}

        for i, retainer_id in enumerate(platform_ids):
            retainer_amount = items["release_amount"][i]
            estimate_total_micros += micros(retainer_amount)
            item = EstimateItem(
                agency_service_id=items["retainer_id"][i],
                agency_service_name=platform_lookup[retainer_id].name,
                advertiser_name=advertiser.name,
                type="retainer",
                estimate_amount=retainer_amount,
                retainer_remark=items["retainer_remark"][i]
            )
            item_list.append(item)

    elif estimate.business_estimate_item_type == 'one_time':
        row_count = len(items["release_amount"])
        for i in range(row_count):
            one_time_amount = items["release_amount"][i]
            estimate_total_micros += micros(one_time_amount)
            item = EstimateItem(
                agency_service_id=items["one_time_id"][i],
                agency_service_name=items["one_time_particular"][i],
                advertiser_name=advertiser.name,
                type="one_time",
                estimate_amount=one_time_amount,
                one_time_particular=items["one_time_particular"][i]
            )
            item_list.append(item)
    return item_list, estimate_total_micros, fee_total_micros