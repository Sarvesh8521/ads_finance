from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from server.settings import templates
from server.db import get_db
from apps.user.agency import controllers as agency_controllers
from apps.user.agency.schemas import AgencyCreate

router = APIRouter(tags=["Agency"])


@router.get("/agency/create", response_class=HTMLResponse)
async def create_agency_form(request: Request):
    return templates.TemplateResponse(
        "agency/create_agency.html",
        {
            "request": request,
            "user": request.state.user,
            "role": request.state.user["role"],
            "active_page": "agencies"
        }
    )


@router.get("/agency", response_class=HTMLResponse)
async def list_agencies(request: Request, db: Session = Depends(get_db)):
    agencies = agency_controllers.get_all_agencies(db)
    context = {
        "request": request,
        "role": request.state.user["role"],
        "user": request.state.user,
        "agencies": agencies,
        "active_page": "agencies"
    }
    return templates.TemplateResponse("agency/agencies.html", context)


@router.post("/agency/create")
async def create_agency(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    name = form.get("name")
    gstin = form.get("gstin")

    if not name or not gstin:
        return templates.TemplateResponse(
            "agency/create_agency.html",
            {
                "request": request,
                "user": request.state.user,
                "role": request.state.user["role"],
                "active_page": "agencies",
                "error": "Both name and GSTIN are required."
            }
        )

    agency_data = AgencyCreate(name=name, gstin=gstin)
    agency_controllers.create_agency(agency_data, db)
    return RedirectResponse(url="/ads-finance/agency", status_code=303)
