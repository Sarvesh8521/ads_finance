from pydantic import BaseModel
from fastapi import Form


class AdvertiserBase(BaseModel):
    name: str
    address: str = ""
    gstin: str


class AdvertiserCreate(AdvertiserBase):
    @classmethod
    def as_form(cls, name: str = Form(...), address: str = Form(...), gstin: str = Form(...)):
        return cls(name=name, address=address, gstin=gstin)


class AdvertiserRead(AdvertiserBase):
    id: int

    class Config:
        orm_mode = True
