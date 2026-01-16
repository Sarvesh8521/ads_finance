from fastapi import APIRouter, Depends
from apps.user.services import get_current_user
from apps.user.models import User, Department
from server.db import get_db
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload

router = APIRouter(prefix="/user", tags=["User"])


@router.get("/me")
def user_home(current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    user = db.query(User).options(joinedload(User.department)).filter(User.id == current_user["id"]).first()
    del current_user['exp']
    return current_user


