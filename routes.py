from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from server.settings import templates
from apps.user.services import get_current_user
from apps.helpers.number_formating import lac_format

from apps.invoice.estimate.routes import router as estimate_routes
from apps.invoice.insertion_order.routes import router as insertion_order_routes
from apps.invoice.advertiser.routes import router as advertiser_order_routes
from apps.invoice.publisher.routes import router as publisher_routes
from apps.user.agency.routes import router as agency_routes
from apps.invoice.purchase_order.routes import router as purchase_order_routes
from apps.invoice.release_order.routes import router as release_order_routes

router = APIRouter(tags=["Web"], dependencies=[Depends(get_current_user)])
templates.env.filters['lac_format'] = lac_format
router.include_router(estimate_routes)
router.include_router(insertion_order_routes)
router.include_router(advertiser_order_routes)
router.include_router(publisher_routes)
router.include_router(agency_routes)
router.include_router(purchase_order_routes)
router.include_router(release_order_routes)


@router.get("/home", response_class=HTMLResponse)
async def home(request: Request):
    context = {
        "request": request,
        "active_page": "home",
        "role": request.state.user["role"],
        "user": request.state.user,
        "thank_you_message": request.session.pop("message", "")
    }
    return templates.TemplateResponse("home.html", context)
    