from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from server.settings import templates
from server.db import get_db
from apps.user.admin.permission.services import PermissionCheck
from apps.invoice.estimate import controllers as estimate_controllers
from apps.invoice.purchase_order import controllers as po_controllers
from apps.invoice.purchase_order.schemas import PurchaseOrderCreate
from apps.helpers.number_formating import lac_format

router = APIRouter(tags=["Purchase Order"])
templates.env.filters['lac_format'] = lac_format


@router.get("/upload-purchase-orders", response_class=HTMLResponse, dependencies=[Depends(PermissionCheck())])
async def get_upload_purchase_orders(request: Request, db: Session = Depends(get_db)):
    estimates, _ = estimate_controllers.get_estimates(request.state.user, db, mode='upload_purchase_orders')
    context = {
        "request": request,
        "active_page": "upload_purchase_orders",
        "role": request.state.user["role"],
        "user": request.state.user,
        "estimates": estimates
    }
    return templates.TemplateResponse("purchase_order/purchase_orders.html", context)


@router.get("/purchase-order/create/{estimate_id}", dependencies=[Depends(PermissionCheck())])
async def purchase_order_form(request: Request, estimate_id: int, db: Session = Depends(get_db)):
    record = estimate_controllers.get_estimate(estimate_id, request.state.user, db)
    context = {"request": request, "role": request.state.user["role"], "user": request.state.user,
               "record": record}
    return templates.TemplateResponse("purchase_order/purchase_order_form.html", context)


@router.post("/purchase-order/create", dependencies=[Depends(PermissionCheck())])
async def create_purchase_order(request: Request,
                                 purchase_order: PurchaseOrderCreate = Depends(PurchaseOrderCreate.as_form),
                                 db: Session = Depends(get_db)):
    po_obj = po_controllers.upload_purchase_order(purchase_order, request.state.user, db)
    request.session["message"] = f"Purchase Order Uploaded <br>PO Number: {po_obj.po_number}"
    return RedirectResponse(url="/ads-finance/home", status_code=303)


@router.get("/purchase-order/download/{estimate_id}")
async def download_po_pdf(estimate_id: int, db: Session = Depends(get_db)):
    po_pdf_file_response = await po_controllers.download_purchase_order(estimate_id, db)
    return po_pdf_file_response
