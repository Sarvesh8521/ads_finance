from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from server.settings import templates
from server.db import get_db
from apps.user.services import get_current_user
from apps.invoice.advertiser import controllers as advertiser_controllers
from apps.invoice.advertiser.schemas import AdvertiserCreate


router = APIRouter(tags=["Advertiser"])


@router.get("/advertiser/create", response_class=HTMLResponse)
async def create_advertiser_form(request: Request):
    return templates.TemplateResponse("advertiser/create_advertiser.html",
                                      {"request": request, "role": request.state.user["role"],
                                       "user": request.state.user})

@router.get("/advertisers", response_class=HTMLResponse)
async def get_advertisers_page(request: Request, db: Session = Depends(get_db)):
    advertisers = advertiser_controllers.get_all_advertisers(db)
    context = {
        "request": request,
        "advertisers": advertisers,
        "role": request.state.user["role"],
        "user": request.state.user
    }
    return templates.TemplateResponse("advertiser/advertisers.html", context)


@router.post("/advertiser/create", tags=["Advertiser"])
def add_advertiser(advertiser: AdvertiserCreate = Depends(AdvertiserCreate.as_form), db: Session = Depends(get_db)):
    advertiser_controllers.create_advertiser(advertiser, db)
    return RedirectResponse(url="/ads-finance/advertisers", status_code=303)


@router.post("/advertiser/modify/{advertiser_id}", tags=["Advertiser"])
def modify_advertiser(advertiser_id: int, advertiser: AdvertiserCreate = Depends(AdvertiserCreate.as_form),
                      db: Session = Depends(get_db)):
    return advertiser_controllers.modify_advertiser(advertiser_id, advertiser, db)