from pydantic import BaseModel
from typing import List, Dict, Optional
from fastapi import Form, HTTPException


class EstimateItemRelease(BaseModel):
    vendor_id: int
    estimate_id: int
    estimate_item_id: int
    estimate_item_type: str
    items: Dict[str, List[str | int]]

    @classmethod
    def as_form(cls, vendor_id: int = Form(...), estimate_id: int = Form(...), estimate_item_id: int = Form(...),
                estimate_item_type: str = Form(...),
                site_name: List[str] = Form(..., alias="site_name[]"),
                ad_unit: List[str] = Form(..., alias="ad_unit[]"),
                buying_type: List[str] = Form(..., alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]")):
        items = {'site_name': site_name, 'ad_unit': ad_unit, 'buying_type': buying_type, 'media_cost': release_amount}
        return cls(vendor_id=vendor_id, estimate_id=estimate_id, estimate_item_id=estimate_item_id,
                   estimate_item_type=estimate_item_type, items=items)


class ReleaseOrderApprovalData(BaseModel):
    release_order_id: int
    release_order_approval: int   # approved=1; rejected=0

    @classmethod
    def as_form(cls, release_order_id: int = Form(...), release_order_approval: int = Form(...)):
        return cls(release_order_id=release_order_id, release_order_approval=release_order_approval)


class ReleaseOrderCreateData(BaseModel):
    release_order_id: int
    items: Dict[str, List[str | int]]
    department_id: int
    team_lead_id: int

    @classmethod
    def as_form(cls, release_order_id: int = Form(...), team_lead_id: int | str = Form(...),
                department_id: int = Form(...),
                site_name: List[str] = Form(..., alias="site_name[]"),
                ad_unit: List[str] = Form(..., alias="ad_unit[]"),
                buying_type: List[str] = Form(..., alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]")):
        items = {'site_name': site_name, 'ad_unit': ad_unit, 'buying_type': buying_type, 'media_cost': release_amount}
        return cls(release_order_id=release_order_id, department_id=department_id,
                   team_approval_by_id=team_lead_id, items=items)


class ReleaseOrderUpdatePaymentData(BaseModel):
    release_order_id: int

    @classmethod
    def as_form(cls, release_order_id: int = Form(...)):
        return cls(release_order_id=release_order_id)


class ReleaseOrderEditAmount(BaseModel):
    release_order_id: int
    items: Dict[str, List[str | int]]
    department_id: int
    team_approval_by_id: int

    @classmethod
    def as_form(cls, release_order_id: int = Form(...), team_approval_by_id: int = Form(...),
                department_id: int = Form(...),
                site_name: List[str] = Form(..., alias="site_name[]"),
                ad_unit: List[str] = Form(..., alias="ad_unit[]"),
                buying_type: List[str] = Form(..., alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]")):
        items = {'site_name': site_name, 'ad_unit': ad_unit, 'buying_type': buying_type, 'media_cost': release_amount}
        return cls(release_order_id=release_order_id, department_id=department_id,
                   team_approval_by_id=team_approval_by_id, items=items)


class ReleaseOrderWithoutIOCreateData(BaseModel):
    release_order_id: Optional[int] = None
    vendor_id: int
    estimate_id: int
    estimate_item_id: int
    estimate_item_type: str
    items: Dict[str, List[str | int]]
    team_lead_id: int
    io_approval_by_id: Optional[int] = None

    @classmethod
    def as_form(cls,
                vendor_id: int = Form(...),
                estimate_id: int = Form(...),
                estimate_item_id: int = Form(...),
                estimate_item_type: str = Form(...),
                team_lead_id: int | str = Form(...),
                site_name: List[str] = Form(..., alias="site_name[]"),
                ad_unit: List[str] = Form(..., alias="ad_unit[]"),
                buying_type: List[str] = Form(..., alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]")):
        items = {'site_name': site_name, 'ad_unit': ad_unit, 'buying_type': buying_type, 'media_cost': release_amount}
        return cls(vendor_id=vendor_id, estimate_id=estimate_id, estimate_item_id=estimate_item_id,
                   team_lead_id=team_lead_id, estimate_item_type=estimate_item_type, items=items,
                   io_approval_by_id=None, release_order_id=None)

