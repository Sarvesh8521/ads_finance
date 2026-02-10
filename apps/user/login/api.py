from fastapi import APIRouter, Depends, Response, Request
from fastapi import HTTPException
from sqlalchemy.orm import Session
from apps.user.login import controllers
from apps.user.api_schemas import LoginData
from server.db import get_db

router = APIRouter(tags=["Login"])


@router.post("/login")
def login(response: Response, login_data: LoginData, db: Session = Depends(get_db)):
    data = controllers.user_login(response, login_data, db)
    if data["failed"]:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return data["user_data"]


@router.post("/admin/login")
def admin_login(response: Response, login_data: LoginData, db: Session = Depends(get_db)):
    data = controllers.admin_login(response, login_data, db)
    if data["failed"]:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return data["user_data"]

