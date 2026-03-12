from fastapi import APIRouter, Depends, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from apps.user.services import admin_required
from apps.user.admin import controllers as user_controllers
from apps.user import models as user_models
from apps.user.schemas import CreateUserSchema
from server.db import get_db
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="templates")

router = APIRouter(
    tags=["Web"],
    dependencies=[Depends(admin_required)]
)


@router.get("/users", response_class=HTMLResponse)
async def get_users(request: Request, db: Session = Depends(get_db)):
    users = user_controllers.get_users(db)
    context = {
        "request": request,
        "active_page": "users",
        "role": request.state.user["role"],
        "user": request.state.user,
        "users": users,
    }
    return templates.TemplateResponse("user/users.html", context)


@router.get("/users/create", response_class=HTMLResponse)
async def create_user_form(request: Request, db: Session = Depends(get_db)):
    context = user_controllers.get_user_form_context(None, db)
    context.update({
        "request": request,
        "edit_user": None,
        "active_page": "users",
        "user": request.state.user
    })
    return templates.TemplateResponse("user/create_edit_user.html", context)


@router.post("/users/create")
async def create_user(
    request: Request,
    user_data: CreateUserSchema = Depends(CreateUserSchema.as_form),
    db: Session = Depends(get_db)
):
    user_controllers.create_user_from_schema(user_data, db, request)
    return RedirectResponse(url="/ads-finance/users", status_code=303)




@router.get("/users/edit/{edit_user_id}", response_class=HTMLResponse)
async def edit_user_form(edit_user_id: int, request: Request, db: Session = Depends(get_db)):
    user = db.query(user_models.User).options(
        joinedload(user_models.User.agencies)).filter(user_models.User.id == edit_user_id).first()
    agencies = db.query(user_models.Agency).all()
    user_agency_ids = [user_agency.id for user_agency in user.agencies]
    print("🧾 Fetched User for Edit:", user.id, "with role_id:", user.role_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    context = user_controllers.get_user_form_context(user, db)
    context.update({
        "request": request,
        "edit_user": user,
        "active_page": "users", 
        "user": request.state.user,
        "agencies": agencies,
        "user_agency_ids": user_agency_ids
    })
    return templates.TemplateResponse("user/create_edit_user.html", context)


@router.post("/users/edit/{user_id}")
async def edit_user(user_id: int, request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    user = db.get(user_models.User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    user_controllers.update_user_from_form(user, form, db)
    return RedirectResponse("/ads-finance/users", status_code=303)
