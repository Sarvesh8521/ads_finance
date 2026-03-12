from passlib.context import CryptContext
from apps.user.models import User
from apps.user.services import create_refresh_token, create_access_token
from apps.helpers.token import generate_reset_token
from apps.helpers.send_email import send_email_async
from apps.helpers.token import verify_reset_token
from server.settings import SECRET_ADMIN_KEY

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def login(response, login_data, db, admin_only):
    login_email = login_data.email.lower()
    user = db.query(User).filter(User.email == login_email).first()
    if admin_only:
        if not (user.role == "super_user" or user.is_superuser == 1):
            return {"failed": True}
    if not user or not pwd_context.verify(login_data.password, user.password_hash):
        return {"failed": True}

    payload = {"email": user.email, "role": user.role.name, "id": user.id}
    if user.role.name == 'Team Lead':
        payload['department_id'] = user.department_id
    if user.is_superuser == 1:
        payload['admin'] = SECRET_ADMIN_KEY
    access_token = create_access_token(payload)
    refresh_token = create_refresh_token(payload)
    response.set_cookie(key="ads_finance_access_token", value=access_token, httponly=True, secure=True,
                        samesite="Strict")
    response.set_cookie(key="ads_finance_refresh_token", value=refresh_token, httponly=True, secure=True,
                        samesite="Strict")
    user_data = {"email": user.email, "access_token": access_token, "refresh_token": refresh_token}
    if user.name is None:
        response.headers["Location"] = "/ads-finance/complete-profile"
    else:
        response.headers["Location"] = "/ads-finance/home"
    response.status_code = 303
    
    data = {"response": response, "user_data": user_data, "failed": False}
    return data



def user_login(response, login_data, db):
    return login(response, login_data, db, False)


def admin_login(response, login_data, db):
    return login(response, login_data, db, True)


def change_password(password_data, user, db):
    user_id = user["id"]
    user = db.query(User).filter(User.id == user_id).first()
    if not pwd_context.verify(password_data.old_password, user.password_hash):
        return {"success": False, "error_detail": "Invalid Credentials"}

    if password_data.new_password != password_data.confirm_password:
        return {"success": False, "error_detail": "Invalid Credentials"}

    user.password_hash = pwd_context.hash(password_data.new_password)
    db.commit()
    return {"success": True}


def forgot_password(email: str, request, db):
    user = db.query(User).filter(User.email == email).first()
    print(f"[DEBUG] Fetched user for email: {email} → {user}") 

    if not user:
        return {"success": False, "message": "If this email is registered, a reset link has been sent."}

    token = generate_reset_token(user.email)
    reset_link = f"{request.base_url}reset-password?token={token}"

    subject = "Reset Your Password"
    body = f"<p>Click the link to reset your password:</p><a href='/ads-finance/{reset_link}'>{reset_link}</a>"

    print(f"[DEBUG] Preparing to send password reset to {user.email}") 
    send_email_async(user.email, subject, body)
    return {"success": True, "message": "A reset link has been sent to your email."}



def reset_password(token: str, password: str, confirm_password: str, db):
    email = verify_reset_token(token)
    if not email:
        return {"success": False, "error": "Invalid or expired token"}

    if password != confirm_password:
        return {"success": False, "error": "Passwords do not match."}

    user = db.query(User).filter(User.email == email).first()
    if not user:
        return {"success": False, "error": "User not found"}

    user.password_hash = pwd_context.hash(password)
    db.commit()

    return {"success": True}
