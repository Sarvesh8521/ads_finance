from pydantic import BaseModel, EmailStr
from typing import List, Optional   
from fastapi import Form

class UserCreate(BaseModel):
    name: Optional[str] = None
    email: EmailStr
    role_id: int
    agency_ids: List[int]

    @classmethod
    def as_form(
        cls, 
        name: Optional[str] = Form(None),
        email: EmailStr = Form(...),
        role_id: int = Form(...),
        agency_ids: List[int] = Form([]),
    ):
        return cls(
            name=name,
            email=email,
            role_id=role_id,
            agency_ids=agency_ids,
        )



class RoleCreate(BaseModel):
    name: str
    permissions: List[str]
    @classmethod
    def as_form(
        cls,
        name: str = Form(...),
        permissions: List[str] = Form([]),
    ):
        return cls(name=name, permissions=permissions)

class RoleModify(BaseModel):
    role_id: int
    name: str
    permissions: List[str]


class PermissionCreate(BaseModel):
    code_name: str
    description: str

    @classmethod
    def as_form(cls, code_name: str = Form(...), description: str = Form(...)):
        return cls(code_name=code_name, description=description)