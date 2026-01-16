from fastapi import HTTPException, Response, Request, Depends
import jwt
from datetime import datetime, timedelta
from server.settings import (ACCESS_TOKEN_SECRET_KEY, REFRESH_TOKEN_SECRET_KEY,
                         ACCESS_TOKEN_EXPIRE_MINUTES, REFRESH_TOKEN_EXPIRE_DAYS, JWT_ALGORITHM)
from server.settings import DEBUG
from server.settings import SECRET_ADMIN_KEY


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, ACCESS_TOKEN_SECRET_KEY, algorithm=JWT_ALGORITHM)


def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, REFRESH_TOKEN_SECRET_KEY, algorithm=JWT_ALGORITHM)


def verify_token(token: str, SECRET_KEY: str):
    try:
        current_user = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
        return {'success': True, 'current_user': current_user}
    except jwt.ExpiredSignatureError:
        return {'success': False, 'detail': "Token expired"}
    except jwt.InvalidTokenError:
        return {'success': False, "detail":"Invalid token"}


def get_user_permissions(request, user):
    if user.get('admin', None) == SECRET_ADMIN_KEY:
        return request.app.state.permissions
    else:
        role = user.get('role', None)
        user_department_id = user.get('department_id', None)
        user_department_name = None
        if not user_department_id is None:
            user_department = request.app.state.cs_departments.get(user_department_id, None)
            if not user_department is None:
                user_department_name = user_department['name']
        if role:
            user_permissions = list(request.app.state.roles[role])
            print(user_department_name, role)
            if user_department_name == 'Customer Service' and role == 'Team Lead':
                if 'approve_release_amount' in user_permissions:
                    user_permissions.remove('approve_release_amount')
                if not 'approve_insertion_order' in user_permissions:
                    user_permissions.append('approve_insertion_order')
            elif role == 'Admin' or role == 'Finance':
                if not 'approve_release_amount' in user_permissions:
                    user_permissions.append('approve_release_amount')
                if not 'approve_insertion_order' in user_permissions:
                    user_permissions.append('approve_insertion_order')

            print(user_permissions)
            return user_permissions
        else:
            return []


def get_current_user(request: Request, response: Response):
    access_token = request.cookies.get("access_token")
    refresh_token = request.cookies.get("refresh_token")

    if not access_token:
        raise HTTPException(status_code=401, detail="Access token missing")

    access_token_check = verify_token(access_token, ACCESS_TOKEN_SECRET_KEY)
    if access_token_check['success']:
        current_user = access_token_check['current_user']
        current_user["permissions"] = get_user_permissions(request, current_user)
        request.state.user = current_user
        return current_user
    else:
        refresh_token_check = verify_token(refresh_token, REFRESH_TOKEN_SECRET_KEY)
        if refresh_token_check['success']:
            current_user = refresh_token_check['current_user']
            refresh_expiry = current_user['exp']
            new_access_token = create_access_token(current_user)
            response.set_cookie(
                key="access_token", value=new_access_token, httponly=True, secure=True, samesite="Strict"
            )
            current_user["permissions"] = get_user_permissions(request, current_user)
            request.state.user = current_user
            return current_user
        else:
            raise HTTPException(status_code=401, detail=refresh_token_check['detail'])


def admin_required(current_user=Depends(get_current_user)):
    if "admin_rights" not in current_user.get("permissions", []):
        raise HTTPException(status_code=403, detail="Admin only")
    return current_user

