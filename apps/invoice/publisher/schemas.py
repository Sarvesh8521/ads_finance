from pydantic import BaseModel
from fastapi import Form


class PublisherBase(BaseModel):
    name: str
    address: str = ""
    gstin: str


class PublisherCreate(PublisherBase):
    @classmethod
    def as_form(cls, name: str = Form(...), address: str = Form(...), gstin: str = Form(...)):
        return cls(name=name, address=address, gstin=gstin)


class PublisherRead(PublisherBase):
    id: int

    class Config:
        from_attributes = True  
