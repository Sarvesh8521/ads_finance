from fastapi import Depends, HTTPException, status
from apps.user.services import get_current_user
from server.settings import SECRET_ADMIN_KEY


def super_admin_required(current_user=Depends(get_current_user)):
    if current_user.get('admin') != SECRET_ADMIN_KEY:
        raise HTTPException(status_code=403, detail="Admin only")
    return current_user
