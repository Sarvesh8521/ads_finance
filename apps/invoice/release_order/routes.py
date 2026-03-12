import json
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from server.settings import templates
from server.db import get_db
from apps.user.admin.permission.services import PermissionCheck
from apps.invoice.release_order import controllers as ro_controllers
from apps.user.team import controllers as team_controllers
from apps.invoice.estimate import controllers as estimate_controllers
from apps.invoice.publisher import controllers as publisher_controllers
from apps.invoice.release_order.schemas import (
    ReleaseOrderApprovalData, ReleaseOrderUpdatePaymentData, ReleaseOrderEditAmount, ReleaseOrderCreateData,
    ReleaseOrderWithoutIOCreateData
)
from apps.helpers.number_formating import lac_format

router = APIRouter(tags=["Release Order"])
templates.env.filters['lac_format'] = lac_format


@router.get("/release-orders", response_class=HTMLResponse)
async def get_release_orders(request: Request, db: Session = Depends(get_db)):
    release_orders = ro_controllers.get_release_orders(request.state.user, db)
    context = {
        "request": request,
        "active_page": "release_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "release_orders": release_orders
    }
    return templates.TemplateResponse("release_order/release_orders.html", context)


@router.get("/release-order/pending-team-approvals", response_class=HTMLResponse,
            dependencies=[Depends(PermissionCheck())])
async def get_pending_team_approval_release_orders(request: Request, db: Session = Depends(get_db)):
    release_orders = ro_controllers.get_pending_team_approval_release_orders(request.state.user, db)
    context = {
        "request": request,
        "active_page": "team_approval_release_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "release_orders": release_orders
    }
    return templates.TemplateResponse("release_order/pending_team_approval_release_orders.html", context)


@router.get("/release-order/pending-finance-approvals", response_class=HTMLResponse,
            dependencies=[Depends(PermissionCheck())])
async def get_pending_finance_approval_release_orders(request: Request, db: Session = Depends(get_db)):
    release_orders = ro_controllers.get_pending_finance_approval_release_orders(request.state.user, db)
    context = {
        "request": request,
        "active_page": "finance_approval_release_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "release_orders": release_orders
    }
    return templates.TemplateResponse("release_order/pending_finance_approval_release_orders.html", context)


@router.get("/release-order/team-approval/{release_order_id}", dependencies=[Depends(PermissionCheck())])
async def get_pending_team_approval_release_order(release_order_id: int, request: Request,
                                                  db: Session = Depends(get_db)):
    context = {
        "request": request,
        "active_page": "release_order_approvals",
        "role": request.state.user["role"],
        "user": request.state.user,
        "form_action": "/ads-finance/release-order/team-approve",
    }
    ctx = ro_controllers.get_pending_team_approval_release_order(
        release_order_id, request.app.state.team_member_role_id, request.state.user, db)
    context.update(ctx)
    return templates.TemplateResponse("release_order/ro_team_approval_form.html", context)


@router.get("/release-order/finance-approval/{release_order_id}", dependencies=[Depends(PermissionCheck())])
async def get_pending_finance_approval_release_order(release_order_id: int, request: Request,
                                                     db: Session = Depends(get_db)):
    release_order = ro_controllers.get_pending_finance_approval_release_order(release_order_id,
                                                                              request.state.user, db)
    context = {
        "request": request,
        "active_page": "release_order_approvals",
        "role": request.state.user["role"],
        "user": request.state.user,
        "release_order": release_order,
        "form_action": "/ads-finance/release-order/finance-approve",
    }
    return templates.TemplateResponse("release_order/release_order_approval_form.html", context)


@router.post("/release-order/team-approve", dependencies=[Depends(PermissionCheck())])
async def team_approve_release_order(request: Request, db: Session = Depends(get_db),
                         approval_data: ReleaseOrderApprovalData = Depends(ReleaseOrderApprovalData.as_form)):
    release_order = ro_controllers.team_approve_release_order(approval_data, request.state.user, db)
    request.session["message"] = (f"Insertion Order {release_order.team_approval_status.capitalize()} "
                                  f"for RO generation"
                                  f"<br>IO Number: {release_order.insertion_order_number_text}")
    return RedirectResponse(url="/ads-finance/home", status_code=303)


@router.post("/release-order/finance-approve", dependencies=[Depends(PermissionCheck())])
async def finance_approve_release_order(request: Request, db: Session = Depends(get_db),
                         approval_data: ReleaseOrderApprovalData = Depends(ReleaseOrderApprovalData.as_form)):
    release_order = ro_controllers.finance_approve_release_order(approval_data, request.state.user, db)
    request.session["message"] = (f"Release Order {release_order.team_approval_status.capitalize()} by Finance"
                                  f"<br>RO Number: {release_order.release_order_number_text}")
    return RedirectResponse(url="/ads-finance/home", status_code=303)


@router.post("/release-order/update-payment", dependencies=[Depends(PermissionCheck())])
async def approve_release_order(request: Request, release_order: ReleaseOrderUpdatePaymentData,
                                db: Session = Depends(get_db)):
    release_order = ro_controllers.update_release_order_payment(release_order.release_order_id,
                                                                request.state.user,
                                                                db)
    return release_order


@router.get("/release-order/download/{release_order_id}")
async def download_ro_pdf(release_order_id: int, request: Request, db: Session = Depends(get_db)):
    pdf_file_response = await ro_controllers.download_release_order(release_order_id, db, request.state.user)
    return pdf_file_response


@router.get("/release-order/modify/{release_order_id}")
async def get_edit_release_order_form(release_order_id: int, request: Request, db: Session = Depends(get_db)):
    release_order = ro_controllers.get_ro_for_modify(
        release_order_id, request.state.user, db)
    edit_release_order_items = json.loads(release_order.release_items)
    remaining_amount = release_order.insertion_amount_total - release_order.media_amount_total
    team_lead_ids = team_controllers.get_team_leads(db)
    estimate_number_text = f"ADS/EST/2025/{release_order.estimate_id:04d}"
    context = {
        "request": request,
        "active_page": "release_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "release_order": release_order,
        "edit_release_order_items": edit_release_order_items,
        "remaining_amount": remaining_amount,
        "estimate_number_text": estimate_number_text,
        "team_lead_ids": team_lead_ids,
    }
    return templates.TemplateResponse("release_order/release_order_edit_form.html", context)


@router.post("/release-order/modify")
async def edit_release_order_amount(request: Request,
                         release_order_data: ReleaseOrderEditAmount = Depends(ReleaseOrderEditAmount.as_form),
                          db: Session = Depends(get_db)):
    release_order_obj = ro_controllers.edit_release_order_amount(release_order_data, request.state.user, db)
    request.session[
        "message"] = f"Modified Release Order  <br>Release Order ID: {release_order_obj.id}"
    return RedirectResponse(url="/ads-finance/home", status_code=303)


@router.get("/release-order/pending-payments", response_class=HTMLResponse,
            dependencies=[Depends(PermissionCheck())])
async def get_release_order_pending_payments(request: Request, db: Session = Depends(get_db)):
    release_orders = ro_controllers.get_release_order_pending_payments(request.state.user, db)
    context = {
        "request": request,
        "active_page": "release_order_pending_payments",
        "role": request.state.user["role"],
        "user": request.state.user,
        "release_orders": release_orders
    }
    return templates.TemplateResponse("release_order/release_order_pending_payments.html", context)


@router.get("/release-order/create/{release_order_id}", dependencies=[Depends(PermissionCheck())])
async def create_release_order_form(release_order_id: int, request: Request,
                                                  db: Session = Depends(get_db)):
    context = {
        "request": request,
        "active_page": "release_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "form_action": "/ads-finance/release-order/create",
    }
    ctx = ro_controllers.create_release_order_form(
        release_order_id, request.app.state.team_member_role_id, request.state.user, db)
    context.update(ctx)
    return templates.TemplateResponse("release_order/ro_create.html", context)


@router.post("/release-order/create", dependencies=[Depends(PermissionCheck())])
async def team_approve_release_order(request: Request, db: Session = Depends(get_db),
                         ro_data: ReleaseOrderCreateData = Depends(ReleaseOrderCreateData.as_form)):
    release_order = ro_controllers.generate_release_order(ro_data, request.state.user, db)
    request.session["message"] = (f"RO Generated for"
                                  f"<br>IO Number: {release_order.insertion_order_number_text}")
    return RedirectResponse(url="/ads-finance/home", status_code=303)


@router.get("/release-order/create-wo-io", response_class=HTMLResponse,
            dependencies=[Depends(PermissionCheck())])
@router.get("/release-order/create-wo-io/{estimate_id}", response_class=HTMLResponse,
            dependencies=[Depends(PermissionCheck())])
async def create_ro_wo_io_form(
        request: Request, estimate_id: int = None, db: Session = Depends(get_db)):
    vendor_ids = publisher_controllers.get_ro_vendors(db)
    estimate_ids = estimate_controllers.get_estimate_ids(request.state.user, db)
    team_lead_ids = team_controllers.get_team_leads(db)
    context = {
        "request": request,
        "active_page": "release_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "vendor_ids": vendor_ids,
        "estimate_ids": estimate_ids,
        "team_lead_ids": team_lead_ids,
        "pre_selected_estimate_id": estimate_id,
    }
    return templates.TemplateResponse("release_order/ro_wo_io_create_form.html", context)


from apps.invoice.insertion_order import controllers as io_controllers
@router.post("/release-order/create-wo-io", dependencies=[Depends(PermissionCheck())])
async def team_approve_release_order(
        request: Request,
        db: Session = Depends(get_db),
        ro_data: ReleaseOrderWithoutIOCreateData = Depends(ReleaseOrderWithoutIOCreateData.as_form)):
    print(ro_data)
    release_order_obj = io_controllers.create_insertion_order(ro_data, request.state.user, db)
    ro_data.release_order_id = release_order_obj.id
    release_order_obj = ro_controllers.generate_release_order(ro_data, request.state.user, db)
    request.session["message"] = (f"RO Generated"
                                  f"<br>Release Order ID: {release_order_obj.id} ")
    return RedirectResponse(url="/ads-finance/home", status_code=303)
