from fastapi import APIRouter, Depends, HTTPException, Request, Form, Path
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from server.settings import templates
from server.db import get_db
from apps.user.admin.services import super_admin_required
from apps.user.admin import controllers as admin_controllers
from apps.user.admin.schemas import PermissionCreate
from apps.user.models import Permission, Role, User
from apps.user import models as user_models


router = APIRouter(tags=["Admin"], dependencies=[Depends(super_admin_required)])


@router.get("/permissions", response_class=HTMLResponse)
async def list_permissions(request: Request, db: Session = Depends(get_db)):
    permissions = admin_controllers.get_permissions_data(db)
    return templates.TemplateResponse("permission/permissions.html", {
        "request": request,
        "permissions": permissions,
        "user": request.state.user,
    })


@router.get("/permissions/edit/{permission_id}", response_class=HTMLResponse)
async def edit_permission_form(permission_id: int, request: Request, db: Session = Depends(get_db)):
    permission = admin_controllers.get_permission_by_id(permission_id, db)
    return templates.TemplateResponse("permissions/edit_permission.html", {
        "request": request,
        "permission": permission,
        "user": request.state.user,
    })


@router.post("/permissions/edit/{permission_id}")
async def update_permission(permission_id: int, request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    update_data = {
        "code_name": form.get("code_name"),
        "name": form.get("name"),
    }
    admin_controllers.update_permission_by_id(permission_id, PermissionCreate(**update_data), db)
    return RedirectResponse(url="/ads-finance/admin/permissions", status_code=303)



@router.get("/permissions/create", response_class=HTMLResponse)
async def create_permission_form(request: Request):
    return templates.TemplateResponse("permissions/create_permission.html", {
        "request": request,
        "user": request.state.user
    })



@router.post("/permissions/create")
async def create_permission(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    permission_data = {
        "code_name": form.get("code_name"),
        "name": form.get("name"),
    }
    admin_controllers.create_permission(PermissionCreate(**permission_data), db)
    return RedirectResponse(url="/ads-finance/admin/permissions", status_code=303)


@router.get("/roles", response_class=HTMLResponse)
async def list_roles(request: Request, db: Session = Depends(get_db)):
    roles = admin_controllers.get_roles(db)
    return templates.TemplateResponse("role/roles.html", {
        "request": request, "roles": roles,
        "user": request.state.user,
        "active_page": "roles"
    })


@router.get("/roles/create", response_class=HTMLResponse)
async def create_role_form(request: Request, db: Session = Depends(get_db)):
    permissions = db.query(Permission).all()
    return templates.TemplateResponse("role/create_edit_role.html", {
        "request": request,
        "permissions": permissions,
        "user": request.state.user,
        "active_page": "roles"
    })


@router.post("/roles/create")
async def create_role(request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    name = form.get("name")
    permission_ids = form.getlist("permission_ids")
    
    permissions = db.query(Permission).filter(Permission.id.in_(permission_ids)).all()
    role = Role(name=name, permissions=permissions)
    db.add(role)
    db.commit()
    return RedirectResponse(url="/ads-finance/roles", status_code=303)


@router.get("/roles/edit/{role_id}", response_class=HTMLResponse)
async def edit_role_form(role_id: int, request: Request, db: Session = Depends(get_db)):
    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    if role.name == "Super Admin":
        raise HTTPException(status_code=403, detail="Editing Super Admin is not allowed")

    permissions = db.query(Permission).all()
    selected_permission_ids = [perm.id for perm in role.permissions]

    context = {
        "request": request,
        "role": role,
        "permissions": permissions,
        "selected_permission_ids": selected_permission_ids,
        "user": request.state.user,
        "active_page": "roles"
    }

    return templates.TemplateResponse("role/create_edit_role.html", context)


@router.post("/roles/edit/{role_id}")
async def update_role(role_id: int, request: Request, db: Session = Depends(get_db)):
    form = await request.form()
    name = form.get("name")
    permission_ids = form.getlist("permission_ids")

    role = db.query(Role).filter(Role.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    if role.name == "Super Admin":
        raise HTTPException(status_code=403, detail="Editing Super Admin is not allowed")

    role.name = name
    role.permissions = db.query(Permission).filter(Permission.id.in_(permission_ids)).all()

    db.commit()
    return RedirectResponse(url="/ads-finance/roles", status_code=303)
