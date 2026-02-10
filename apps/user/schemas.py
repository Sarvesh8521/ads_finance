from pydantic import BaseModel
from typing import List, Optional
from fastapi import Form


class CreateUserSchema(BaseModel):
    name: str
    email: str
    role_id: int
    agency_ids: Optional[List[int]] = []
    is_active: Optional[bool] = False
    is_superuser: Optional[bool] = False
    is_staff: Optional[bool] = False
    department_id: Optional[int] = None

    @classmethod
    def as_form(
        cls,
        name: str = Form(...),
        email: str = Form(...),
        role_id: int = Form(...),
        agency_ids: Optional[List[int]] = Form([]),
        is_active: Optional[bool] = Form(False),
        is_superuser: Optional[bool] = Form(False),
        is_staff: Optional[bool] = Form(False),
        department_id: Optional[int] = Form(None),
    ):
        return cls(
            name=name,
            email=email,
            role_id=role_id,
            agency_ids=agency_ids,
            is_active=is_active,
            is_superuser=is_superuser,
            is_staff=is_staff,
            department_id=department_id,
        )
    

    