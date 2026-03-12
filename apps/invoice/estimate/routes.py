import math
from fastapi import APIRouter, Depends, Request, Query , HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from server.settings import templates
from server.db import get_db
from apps.user.admin.permission.services import PermissionCheck
from apps.invoice.estimate import controllers as estimate_controllers
from apps.user.team import controllers as team_controllers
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


@router.get("/estimate/approvals", response_class=HTMLResponse)
async def estimate_approval_dashboard(
    request: Request,
    db: Session = Depends(get_db),
):
    user = request.state.user

    if user["role"] not in ["Admin", "Team Lead", "Finance"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    estimates = estimate_controllers.get_pending_estimates(user, db)

    return templates.TemplateResponse(
        "estimate/estimate_approvals.html",
        {
            "request": request,
            "user": user,
            "estimates": estimates,
            "active_page": "estimate_approvals",
        }
    )


@router.get("/estimate/approve/{estimate_id}")
async def check_estimate_approval(
    estimate_id: int,
    request: Request,
    db: Session = Depends(get_db)
):
    record = estimate_controllers.get_estimate(estimate_id, request.state.user, db)
    record.campaign_duration = (record.campaign_end_date - record.campaign_start_date).days
    context = {"request": request, "estimate": record, "user": request.state.user, }
    return templates.TemplateResponse("estimate/check_approval_page.html", context)


@router.post("/estimate/approve/{estimate_id}")
async def approve_estimate_web(
    estimate_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    user = request.state.user

    if user["role"] not in ["Admin", "Team Lead", "Finance"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    estimate_obj = estimate_controllers.approve_estimate(estimate_id, user, db)
    request.session["message"] = ("Estimate approved successfully "
                                  f"<br>Estimate Number: {estimate_obj.estimate_number_text}")
    return RedirectResponse(url="/ads-finance/home", status_code=303)

@router.get("/estimate/approved", response_class=HTMLResponse)
async def approved_estimates_page(
    request: Request,
    db: Session = Depends(get_db),
):
    user = request.state.user

    if user["role"] not in ["Admin", "Team Lead", "Finance"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    estimates = estimate_controllers.get_approved_estimates(user, db)

    return templates.TemplateResponse(
        "estimate/approved_estimates.html",
        {
            "request": request,
            "user": user,
            "estimates": estimates,
            "active_page": "approved_estimates",
        }
    )


@router.post("/estimate/reject/{estimate_id}")
async def reject_estimate_web(
    estimate_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    user = request.state.user

    if user["role"] not in ["Admin", "Team Lead", "Finance"]:
        raise HTTPException(status_code=403, detail="Not authorized")

    estimate_controllers.reject_estimate(estimate_id, user, db)
    request.session["message"] = "Estimate rejected successfully"
    return RedirectResponse(url="/ads-finance/home", status_code=303)




@router.get("/estimate/create", response_class=HTMLResponse, dependencies=[Depends(PermissionCheck())])
async def create_record_form(request: Request, db: Session = Depends(get_db)):
    context = {"request": request, "role": request.state.user["role"], 'user': request.state.user}
    agency_services = request.app.state.estimate_creation_view_agency_services
    advertiser_ids = advertiser_controllers.get_all_advertisers(db)
    team_lead_ids = team_controllers.get_team_leads(db)
    context['team_lead_ids'] = team_lead_ids
    context['agency_services'] = agency_services
    context['advertiser_ids'] = advertiser_ids
    context['estimate_business_estimate_item_type'] = 'media'
    context['form_action'] = '/ads-finance/estimate/create'
    context['form_mode'] = 'create'
    return templates.TemplateResponse("estimate/create_estimate.html", context)


@router.post("/estimate/create", dependencies=[Depends(PermissionCheck())])
async def create_record(request: Request, estimate: EstimateCreate = Depends(EstimateCreate.as_form),
                        db: Session = Depends(get_db)):
    estimate_obj = estimate_controllers.create_estimate(estimate, request.state.user, db)
    request.session["message"] = f"Estimate Created <br>Estimate ID: {estimate_obj.id}"
    return RedirectResponse(url="/ads-finance/home", status_code=303)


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
    context['estimate_items'] = [t.to_dict() for t in estimate.estimate_items]
    context['estimate_business_estimate_item_type'] = estimate.business_estimate_item_type
    context['form_action'] = '/ads-finance/estimate/edit'
    context['form_mode'] = 'edit'
    return templates.TemplateResponse("estimate/edit_estimate.html", context)


@router.post("/estimate/edit")
async def edit_estimate(request: Request, estimate_data: EstimateEdit = Depends(EstimateEdit.as_form),
                        db: Session = Depends(get_db)):
    estimate_obj = estimate_controllers.edit_estimate(estimate_data, request.state.user, db)
    request.session["message"] = f"Estimate Edited <br>Estimate ID: {estimate_obj.id}"
    return RedirectResponse(url="/ads-finance/home", status_code=303)



@router.get("/estimate/{estimate_id}/view", response_class=HTMLResponse)
async def view_estimate_detail(
    estimate_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    estimate = estimate_controllers.get_estimate(
        estimate_id,
        request.state.user,
        db,
    )

    if estimate.status != "approved":
        raise HTTPException(status_code=403, detail="Estimate not approved")

    return templates.TemplateResponse(
        "estimate/estimate_detail.html",
        {
            "request": request,
            "user": request.state.user,
            "estimate": estimate,
        }
    )
