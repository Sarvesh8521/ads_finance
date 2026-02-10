from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from apps.user.admin import controllers
from apps.user.api_schemas import UserCreate
from apps.user.admin.schemas import RoleCreate, RoleModify, PermissionCreate
from apps.user.admin.services import super_admin_required
from server.db import get_db


router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(super_admin_required)])


@router.get("/me")
def admin_home(request: Request):
    return request.state.user

