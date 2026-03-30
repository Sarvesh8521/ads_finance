import json
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from templating import templates
from server.db import get_db
from apps.user.admin.permission.services import PermissionCheck
from apps.invoice.estimate import controllers as estimate_controllers
from apps.invoice.insertion_order import controllers as io_controllers
from apps.invoice.publisher import controllers as publisher_controllers
from apps.user.team import controllers as team_controllers
from apps.helpers.number_formating import lac_format
from .schemas import InsertionOrderCreationFormData, InsertionOrderModifyFormData, InsertionOrderApprovalData

router = APIRouter(tags=["Insertion Order"])



@router.get("/insertion-orders", response_class=HTMLResponse)
async def get_insertion_orders(request: Request, db: Session = Depends(get_db)):
    insertion_orders = io_controllers.get_insertion_orders(request.state.user, db)
    context = {
        "request": request,
        "active_page": "insertion_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "insertion_orders": insertion_orders
    }
    return templates.TemplateResponse("insertion_order/insertion_orders.html", context)


@router.get("/insertion-order/create", response_class=HTMLResponse,
            dependencies=[Depends(PermissionCheck())])
@router.get("/insertion-order/create/{estimate_id}", response_class=HTMLResponse,
            dependencies=[Depends(PermissionCheck())])
async def create_insertion_order_form(
        request: Request, estimate_id: int = None, db: Session = Depends(get_db)):
    vendor_ids = publisher_controllers.get_ro_vendors(db)
    estimate_ids = estimate_controllers.get_estimate_ids(request.state.user, db)
    team_lead_ids = team_controllers.get_team_leads(db)
    context = {
        "request": request,
        "active_page": "insertion_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "vendor_ids": vendor_ids,
        "estimate_ids": estimate_ids,
        "team_lead_ids": team_lead_ids,
        "pre_selected_estimate_id": estimate_id,
        "departments": request.app.state.departments
    }
    return templates.TemplateResponse("insertion_order/insertion_order_form.html", context)


@router.post("/insertion-order/create", dependencies=[Depends(PermissionCheck())])
async def create_insertion_order(
        request: Request,
        io_data: InsertionOrderCreationFormData = Depends(InsertionOrderCreationFormData.as_form),
        db: Session = Depends(get_db)
):
    release_order_obj = io_controllers.create_insertion_order(io_data, request.state.user, db)
    request.session["message"] = (f"Insertion Order Generated <br>IO Number: "
                                  f"{release_order_obj.insertion_order_number_text}")
    return RedirectResponse(url="/ads-finance/home", status_code=303)


@router.get("/insertion-order/approvals", response_class=HTMLResponse,
            dependencies=[Depends(PermissionCheck())])
async def get_pending_cs_approval_insertion_orders(request: Request, db: Session = Depends(get_db)):
    insertion_orders = io_controllers.get_pending_cs_approval_insertion_orders(request.state.user, db)
    context = {
        "request": request,
        "active_page": "cs_approval_insertion_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "insertion_orders": insertion_orders,
        "departments": request.app.state.departments
    }
    return templates.TemplateResponse("insertion_order/pending_cs_approval_insertion_orders.html", context)


@router.get("/insertion-order/approval/{insertion_order_id}", dependencies=[Depends(PermissionCheck())])
async def get_pending_team_approval_insertion_order(insertion_order_id: int, request: Request,
                                                  db: Session = Depends(get_db)):
    insertion_order = io_controllers.get_pending_cs_approval_insertion_order(insertion_order_id, request.state.user, db)
    context = {
        "request": request,
        "active_page": "cs_approval_insertion_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "insertion_order": insertion_order,
        "form_action": "/ads-finance/insertion-order/cs-approve",
    }
    return templates.TemplateResponse("insertion_order/insertion_order_cs_approval_form.html",
                                      context)

@router.post("/insertion-order/cs-approve", dependencies=[Depends(PermissionCheck())])
async def cs_approve_insertion_order(request: Request, db: Session = Depends(get_db),
                         approval_data: InsertionOrderApprovalData = Depends(InsertionOrderApprovalData.as_form)):
    insertion_order = io_controllers.cs_approve_release_order(approval_data, request.state.user, db)
    request.session["message"] = (f"Insertion Order {insertion_order.io_approval_status.capitalize()} by CS Head"
                                  f"<br>IO Number: {insertion_order.insertion_order_number_text}")
    return RedirectResponse(url="/ads-finance/home", status_code=303)


@router.get("/insertion-order/modify/{insertion_order_id}")
async def get_edit_insertion_order_form(insertion_order_id: int, request: Request, db: Session = Depends(get_db)):
    insertion_order = io_controllers.get_io_for_modify(
        insertion_order_id, request.state.user, db)
    team_lead_ids = team_controllers.get_team_leads(db)
    edit_insertion_order_items = json.loads(insertion_order.insertion_items)
    remaining_amount = insertion_order.estimate.estimate_amount - insertion_order.estimate.released_amount

    estimate_number_text = f"ADS/EST/2025/{insertion_order.estimate_id:04d}"
    context = {
        "request": request,
        "active_page": "insertion_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "insertion_order": insertion_order,
        "edit_insertion_order_items": edit_insertion_order_items,
        "remaining_amount": remaining_amount,
        "estimate_number_text": estimate_number_text,
        "team_lead_ids": team_lead_ids,
        "departments": request.app.state.departments
    }
    return templates.TemplateResponse("insertion_order/insertion_order_edit_form.html", context)


@router.post("/insertion-order/modify")
async def edit_insertion_order_amount(
        request: Request,
        insertion_order_data: InsertionOrderModifyFormData = Depends(InsertionOrderModifyFormData.as_form),
        db: Session = Depends(get_db)
):
    insertion_order_obj = io_controllers.edit_insertion_order_amount(insertion_order_data, request.state.user, db)
    request.session[
        "message"] = f"Modified Insertion Order  <br>IO Number: {insertion_order_obj.insertion_order_number_text}"
    return RedirectResponse(url="/ads-finance/home", status_code=303)


@router.get("/insertion-order/download/{insertion_order_id}")
async def download_io_pdf(insertion_order_id: int, request: Request, db: Session = Depends(get_db)):
    pdf_file_response = await io_controllers.download_insertion_order(insertion_order_id, db, request.state.user)
    return pdf_file_response


