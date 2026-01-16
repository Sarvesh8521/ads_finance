import math
from fastapi import APIRouter, Depends, Request, Query
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from server.settings import templates
from server.db import get_db
from apps.user.admin.permission.services import PermissionCheck
from apps.invoice.estimate import controllers as estimate_controllers
from apps.invoice.advertiser import controllers as advertiser_controllers
from apps.invoice.estimate.schemas import EstimateCreate, EstimateEdit
from apps.helpers.number_formating import lac_format
from server.settings import PAGINATION_MODE

router = APIRouter(tags=["Estimate"])
templates.env.filters['lac_format'] = lac_format


@router.get("/record/{estimate_id}", response_class=HTMLResponse)
async def read_record(estimate_id: int, request: Request, db: Session = Depends(get_db)):
    record = estimate_controllers.get_estimate(estimate_id, request.state.user, db)
    context = {"request": request, "record": record, "user": request.state.user,}
    return templates.TemplateResponse("estimate/view_record.html", context)


@router.get("/records", response_class=HTMLResponse)
async def read_records(
    request: Request,
    db: Session = Depends(get_db),
    advertiser_id: str = Query("", alias="advertiser_id"),
    page_no: int = 1,
    page_size: int = 10
):
    
    if advertiser_id == "":
        advertiser_id_filter = None
    else:
        advertiser_id_filter = int(advertiser_id)

    estimates, total_count = estimate_controllers.get_estimates(
        request.state.user, db, page_no=page_no, page_size=page_size,
        advertiser_id=advertiser_id_filter
    )
    if page_no and page_size and PAGINATION_MODE:
        total_pages = math.ceil(total_count / page_size)
    else:
        total_count = len(estimates)
        total_pages = 1
        page_size = total_count

    advertiser_ids = advertiser_controllers.get_all_advertisers(db)

    if request.headers.get("hx-request"):
        return templates.TemplateResponse("estimate/estimates.html", {
            "request": request,
            "active_page": "estimates",
            "role": request.state.user["role"],
            "user": request.state.user,
            "estimates": estimates,
            "page_no": page_no,
            "page_size": page_size,
            "pagination_mode": PAGINATION_MODE,
            "total_count": total_count,
            "total_pages": total_pages,
            "advertiser_ids": advertiser_ids,
            "selected_advertiser_id": advertiser_id_filter,

        })

    return templates.TemplateResponse(
        "estimate/estimates.html", 
        {   
            "request": request,
            "active_page": "estimates",
            "role": request.state.user["role"],
            "user": request.state.user,
            "estimates": estimates,
            "page_no": page_no,
            "page_size": page_size,
            "pagination_mode": PAGINATION_MODE,
            "total_count": total_count,
            "total_pages": total_pages,
            "advertiser_ids": advertiser_ids,
            "selected_advertiser_id": advertiser_id_filter,           
       })



@router.get("/estimate/create", response_class=HTMLResponse, dependencies=[Depends(PermissionCheck())])
async def create_record_form(request: Request, db: Session = Depends(get_db)):
    context = {"request": request, "role": request.state.user["role"], 'user': request.state.user}
    agency_services = request.app.state.estimate_creation_view_agency_services
    advertiser_ids = advertiser_controllers.get_all_advertisers(db)
    context['agency_services'] = agency_services
    context['advertiser_ids'] = advertiser_ids
    context['estimate_business_transaction_type'] = 'media'
    context['form_action'] = '/estimate/create'
    context['form_mode'] = 'create'
    return templates.TemplateResponse("estimate/create_estimate.html", context)


@router.post("/estimate/create", dependencies=[Depends(PermissionCheck())])
async def create_record(request: Request, estimate: EstimateCreate = Depends(EstimateCreate.as_form),
                        db: Session = Depends(get_db)):
    estimate_obj = estimate_controllers.create_estimate(estimate, request.state.user, db)
    request.session["message"] = f"Estimate Created <br>Estimate Number: {estimate_obj.estimate_number_text}"
    return RedirectResponse(url="/home", status_code=303)


@router.get("/estimate/download/{estimate_id}")
async def download_estimate_pdf(estimate_id: int, db: Session = Depends(get_db)):
    estimate_pdf_file_response = await estimate_controllers.download_estimate_pdf(estimate_id, db)
    return estimate_pdf_file_response


@router.get("/estimate/edit/{estimate_id}", response_class=HTMLResponse)
async def edit_estimate_form(estimate_id: int, request: Request, db: Session = Depends(get_db)):
    estimate = estimate_controllers.get_estimate(estimate_id, request.state.user, db)
    agency_services = request.app.state.estimate_creation_view_agency_services
    advertiser_ids = advertiser_controllers.get_all_advertisers(db)
    context = {"request": request, "user": request.state.user}
    context['agency_services'] = agency_services
    context['advertiser_ids'] = advertiser_ids
    context['estimate_number_text'] = estimate.estimate_number_text
    context['estimate_id'] = estimate.id
    context['estimate_advertiser_id'] = estimate.advertiser_id
    context['estimate_campaign_name'] = estimate.campaign_name
    start_date = estimate.campaign_start_date
    end_date = estimate.campaign_end_date
    context['campaign_duration'] = (end_date - start_date).days
    context['estimate_campaign_start_date'] = start_date.strftime("%Y-%m-%d")
    context['estimate_campaign_end_date'] = end_date.strftime("%Y-%m-%d")
    context['estimate_transactions'] = [t.to_dict() for t in estimate.transactions]
    context['estimate_business_transaction_type'] = estimate.business_transaction_type
    context['form_action'] = '/estimate/edit'
    context['form_mode'] = 'edit'
    return templates.TemplateResponse("estimate/edit_estimate.html", context)


@router.post("/estimate/edit")
async def edit_estimate(request: Request, estimate_data: EstimateEdit = Depends(EstimateEdit.as_form),
                        db: Session = Depends(get_db)):
    estimate_obj = estimate_controllers.edit_estimate(estimate_data, request.state.user, db)
    request.session["message"] = f"Estimate Edited <br>Estimate Number: {estimate_obj.estimate_number_text}"
    return RedirectResponse(url="/home", status_code=303)
