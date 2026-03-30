from pydantic import BaseModel
from typing import List, Dict, Optional
from fastapi import Form, HTTPException


class InsertionOrderCreationFormData(BaseModel):
    vendor_id: int
    estimate_id: int
    estimate_item_id: int
    estimate_item_type: str
    items: Dict[str, List[str | int]]
    io_approval_by_id: int
    department_id: int
    team_lead_id: int

    @classmethod
    def as_form(cls, vendor_id: int = Form(...), estimate_id: int = Form(...), estimate_item_id: int = Form(...),
                estimate_item_type: str = Form(...), department_id: int = Form(...),
                team_lead_id: int = Form(...),
                io_approval_by_id: int | None = Form(None),
                site_name: List[str] = Form(default=[], alias="site_name[]"),
                ad_unit: List[str] = Form(default=[], alias="ad_unit[]"),
                buying_type: List[str] = Form(default=[], alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]"),
                particulars: List[str] = Form(default=[], alias="particulars[]"),
                ):
        items = {
            'site_name': site_name,
            'ad_unit': ad_unit,
            'buying_type': buying_type,
            'particulars': particulars,
            'media_cost': release_amount
        }
        return cls(vendor_id=vendor_id, estimate_id=estimate_id, estimate_item_id=estimate_item_id,
                   io_approval_by_id=io_approval_by_id, department_id=department_id, team_lead_id=team_lead_id,
                   estimate_item_type=estimate_item_type, items=items)


class InsertionOrderModifyFormData(BaseModel):
    release_order_id: int
    items: Dict[str, List[str | int]]
    team_lead_id: int
    io_approval_by_id: int
    department_id: int

    @classmethod
    def as_form(cls, release_order_id: int = Form(...), site_name: List[str] = Form(..., alias="site_name[]"),
                team_lead_id: int = Form(...), department_id: int = Form(...),
                io_approval_by_id: int = Form(...),
                ad_unit: List[str] = Form(..., alias="ad_unit[]"),
                buying_type: List[str] = Form(..., alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]"),
                particulars: List[int] = Form(..., alias="particulars[]"),
                ):
        items = {
            'site_name': site_name,
            'ad_unit': ad_unit,
            'buying_type': buying_type,
            'media_cost': release_amount,
            'particulars': particulars
        }
        return cls(release_order_id=release_order_id, io_approval_by_id=io_approval_by_id,
                   team_lead_id=team_lead_id, department_id=department_id,items=items)



class InsertionOrderApprovalData(BaseModel):
    insertion_order_id: int
    insertion_order_approval: int   # approved=1; rejected=0

    @classmethod
    def as_form(cls, insertion_order_id: int = Form(...), insertion_order_approval: int = Form(...)):
        return cls(insertion_order_id=insertion_order_id, insertion_order_approval=insertion_order_approval)