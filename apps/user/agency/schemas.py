from pydantic import BaseModel

class AgencyCreate(BaseModel):
    name: str
    gstin: str

class AgencyOut(BaseModel):
    id: int
    name: str

    class Config:
        orm_mode = True
