from pydantic import BaseModel, EmailStr
from fastapi import Form
from typing import Optional


class UserCreate(BaseModel):
    name: Optional[str] = None
    email: EmailStr
    password: str
    role_id: int
    registered_by: Optional[int] = None

    @classmethod
    def as_form(
        cls,
        name: Optional[str] = Form(None),
        email: EmailStr = Form(...),
        password: str = Form(...),
        role_id: int = Form(...),
        registered_by: Optional[int] = Form(None)
    ):
        return cls(
            name=name,
            email=email,
            password=password,
            role_id=role_id,
            registered_by=registered_by
        )


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role_id: int
    registered_by: Optional[int] = None


    class Config:
        orm_mode = True


class LoginData(BaseModel):
    email: EmailStr
    password: str

    @classmethod
    def as_form(cls, email: EmailStr = Form(...), password: str = Form(...)):
        return cls(email=email, password=password)


class ChangePassword(BaseModel):
    old_password: str
    new_password: str
    confirm_password: str

    @classmethod
    def as_form(cls, old_password: str = Form(...), new_password: str = Form(...), confirm_password: str = Form(...)):
        return cls(old_password=old_password, new_password=new_password, confirm_password=confirm_password)


