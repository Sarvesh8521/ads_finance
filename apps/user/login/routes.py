from fastapi import Request, Response, APIRouter, Depends, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from server.settings import templates
from server.db import get_db
from apps.user.login import controllers as login_controllers
from apps.user.services import get_current_user, create_access_token
from apps.user.api_schemas import LoginData, ChangePassword
from apps.user.models import User
from apps.helpers.token import generate_reset_token, verify_reset_token
from apps.helpers.send_email import send_email_async



router = APIRouter(tags=["Login"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

@router.get("/")
async def home(request: Request):
    return RedirectResponse(url="/ads-finance/login", status_code=303)


@router.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@router.post("/login")
async def login_post(request: Request, response: Response,
                     login_data: LoginData = Depends(LoginData.as_form),
                     db: Session = Depends(get_db)):
    data = login_controllers.user_login(response, login_data, db)
    if data["failed"]:
        return templates.TemplateResponse("login.html", {"request": request,
                                                         "error": "Invalid credentials"})
    return data["response"]


@router.get("/admin/login", response_class=HTMLResponse)
async def admin_login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})


@router.post("/admin/login")
async def admin_login_post(request: Request, response: Response,
                     login_data: LoginData= Depends(LoginData.as_form),
                     db: Session = Depends(get_db)):
    data = login_controllers.admin_login(response, login_data, db)
    if data["failed"]:
        return templates.TemplateResponse("login.html", {"request": request,
                                                         "error": "Invalid credentials"})
    login_response = data["response"]
    login_response.status_code = 303
    login_response.headers["Location"] = "/api/admin/me"
    return response


@router.get("/logout")
async def logout():
    response = RedirectResponse(url="/ads-finance/login", status_code=303)
    response.delete_cookie("ads_finance_access_token")
    response.delete_cookie("ads_finance_refresh_token")
    return response



@router.get("/change-password", response_class=HTMLResponse)
async def change_password_form(request: Request, user = Depends(get_current_user)):
    return templates.TemplateResponse(
        "change_password.html",
        {
            "request": request,
            "user": user,
        })

@router.post("/change-password", response_class=HTMLResponse)
async def change_password(request: Request, password_data: ChangePassword = Depends(ChangePassword.as_form),
                          db: Session = Depends(get_db), user = Depends(get_current_user)):
    response = login_controllers.change_password(password_data, request.state.user, db)
    if not response["success"]:
        return templates.TemplateResponse("change_password.html", {
            "request": request,
            "user": user,
            "error": response["error_detail"]
        })

    return RedirectResponse(url="/ads-finance/estimates", status_code=303)


@router.get("/forgot-password", response_class=HTMLResponse)
async def forgot_password_form(request: Request):
    return templates.TemplateResponse("forgot_password/forgot_password.html", {"request": request})


@router.post("/forgot-password", response_class=HTMLResponse)
async def process_forgot_password(request: Request, email: str = Form(...), db: Session = Depends(get_db)):
    result = login_controllers.forgot_password(email, request, db)
    return templates.TemplateResponse("forgot_password/forgot_password.html", {
        "request": request,
        "message": result["message"]
    })


@router.get("/reset-password", response_class=HTMLResponse)
async def reset_password_form(request: Request, token: str):
    email = verify_reset_token(token)
    if not email:
        return HTMLResponse("Invalid or expired token", status_code=400)

    return templates.TemplateResponse("forgot_password/reset_password.html", {
        "request": request,
        "token": token,
        "user": None
    })


@router.post("/reset-password", response_class=HTMLResponse)
async def process_reset_password(
    request: Request,
    token: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    result = login_controllers.reset_password(token, password, confirm_password, db)

    if not result["success"]:
        return templates.TemplateResponse("forgot_password/reset_password.html", {
            "request": request,
            "token": token,
            "user": None,
            "error": result.get("error")
        })

    return templates.TemplateResponse("forgot_password/reset_password.html", {
        "request": request,
        "success": True,
        "user": None
    })


@router.get("/complete-profile", response_class=HTMLResponse)
async def complete_profile_get(request: Request, user=Depends(get_current_user)):
    return templates.TemplateResponse("profile/complete_profile.html", {"request": request, "user": user})

@router.post("/complete-profile", response_class=HTMLResponse)
async def complete_profile_post(
    request: Request,
    name: str = Form(...),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user = db.query(User).filter(User.id == current_user["id"]).first()
    user.name = name
    db.commit()
    return RedirectResponse(url="/ads-finance/estimates", status_code=303)

@router.get("/profile", response_class=HTMLResponse)
async def user_profile(request: Request, db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    user = db.query(User).filter(User.id == current_user["id"]).first()
    return templates.TemplateResponse("profile/profile.html", {"request": request, "user": user})


