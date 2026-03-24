from apps.user.services import admin_required
from fastapi import APIRouter, Depends, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from apps.user.department import controllers as dept_controllers
from apps.user.models import Department, User, Role
from server.db import get_db
from fastapi.templating import Jinja2Templates
from apps.user.department.startup_events import load_departments_for_app

templates = Jinja2Templates(directory="templates")

router = APIRouter(
    tags=["Web"],
    dependencies=[Depends(admin_required)]
)


@router.get("/departments", response_class=HTMLResponse)
async def list_departments(request: Request, db: Session = Depends(get_db)):
    departments = dept_controllers.get_departments(db)
    context = {
        "request": request,
        "departments": departments,
        "user": request.state.user,
        "active_page": "departments"
    }
    return templates.TemplateResponse("department/list_departments.html", context)
 

@router.get("/departments/create", response_class=HTMLResponse)
async def create_department_form(request: Request, db: Session = Depends(get_db)):
    team_leads = db.query(User).join(Role).filter(Role.name == "Team Lead").all()
    context = {
        "request": request,
        "department": None,
        "user": request.state.user,
        "active_page": "departments",
        "team_leads": team_leads,
        "selected_team_lead_ids": [],
    }
    return templates.TemplateResponse("department/create_edit_departments.html", context)


@router.post("/departments/create")
async def create_department(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    try:
        dept_controllers.create_department(form, db)
        load_departments_for_app(request.app)
    except ValueError as e:
        context = {
            "request": request,
            "department": None,
            "error": str(e),
            "user": request.state.user,
            "active_page": "departments"
        }
        return templates.TemplateResponse("department/create_edit_departments.html", context)
    return RedirectResponse(url="/ads-finance/departments", status_code=303)


@router.get("/departments/edit/{department_id}", response_class=HTMLResponse)
async def edit_department_form(department_id: int, request: Request, db: Session = Depends(get_db)):
    department = dept_controllers.get_department_by_id(department_id, db)
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    team_leads = (
        db.query(User)
          .join(Role)
          .filter(Role.name == "Team Lead")
          .all()
    )
    selected_team_lead_ids = [
        u.id
        for u in department.team_leads
    ]
    context = {
        "request": request,
        "department": department,
        "user": request.state.user,
        "active_page": "departments",
        "team_leads": team_leads,
        "selected_team_lead_ids": selected_team_lead_ids,
    }
    return templates.TemplateResponse("department/create_edit_departments.html", context)




@router.post("/departments/edit/{department_id}")
async def edit_department(department_id: int, request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    department = dept_controllers.get_department_by_id(department_id, db)
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    try:
        dept_controllers.update_department(department, form, db)
        load_departments_for_app(request.app)
    except ValueError as e:
        context = {
            "request": request,
            "department": department,
            "error": str(e),
            "user": request.state.user,
            "active_page": "departments"
        }
        return templates.TemplateResponse("department/create_edit_departments.html", context)
    return RedirectResponse(url="/ads-finance/departments", status_code=303)
