from pydantic import BaseModel
from typing import List, Dict, Union
from fastapi import Form, HTTPException


class TransactionRelease(BaseModel):
    vendor_id: int
    estimate_id: int
    transaction_id: int
    transaction_type: str
    team_lead_id: int
    items: Dict[str, List[str | int]]

    @classmethod
    def as_form(cls, vendor_id: int = Form(...), estimate_id: int = Form(...), transaction_id: int = Form(...),
                transaction_type: str = Form(...), team_lead_id: int = Form(...),
                site_name: List[str] = Form(..., alias="site_name[]"),
                ad_unit: List[str] = Form(..., alias="ad_unit[]"),
                buying_type: List[str] = Form(..., alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]")):
        items = {'site_name': site_name, 'ad_unit': ad_unit, 'buying_type': buying_type, 'media_cost': release_amount}
        return cls(vendor_id=vendor_id, estimate_id=estimate_id, transaction_id=transaction_id,
                   team_lead_id=team_lead_id, transaction_type=transaction_type, items=items)


class ReleaseOrderApprovalData(BaseModel):
    release_order_id: int
    release_order_approval: int   # approved=1; rejected=0

    @classmethod
    def as_form(cls, release_order_id: int = Form(...), release_order_approval: int = Form(...)):
        return cls(release_order_id=release_order_id, release_order_approval=release_order_approval)


class ReleaseOrderCreateData(BaseModel):
    release_order_id: int
    deliverable_by: Union[int, None]
    items: Dict[str, List[str | int]]
    release_order_approval: int

    @classmethod
    def as_form(cls, release_order_id: int = Form(...), deliverable_by: int | str = Form(...),
                release_order_approval: int = Form(...),
                site_name: List[str] = Form(..., alias="site_name[]"),
                ad_unit: List[str] = Form(..., alias="ad_unit[]"),
                buying_type: List[str] = Form(..., alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]")):
        items = {'site_name': site_name, 'ad_unit': ad_unit, 'buying_type': buying_type, 'media_cost': release_amount}
        print("deliverable_by", deliverable_by, type(deliverable_by))
        if deliverable_by == "":
            deliverable_by = None
        else:
            deliverable_by = int(deliverable_by)
        return cls(release_order_id=release_order_id, deliverable_by=deliverable_by,
                   release_order_approval=release_order_approval, items=items)


class ReleaseOrderUpdatePaymentData(BaseModel):
    release_order_id: int

    @classmethod
    def as_form(cls, release_order_id: int = Form(...)):
        return cls(release_order_id=release_order_id)


class ReleaseOrderEditAmount(BaseModel):
    release_order_id: int
    items: Dict[str, List[str | int]]

    @classmethod
    def as_form(cls, release_order_id: int = Form(...), site_name: List[str] = Form(..., alias="site_name[]"),
                ad_unit: List[str] = Form(..., alias="ad_unit[]"),
                buying_type: List[str] = Form(..., alias="buying_type[]"),
                release_amount: List[int] = Form(..., alias="release_amount[]")):
        items = {'site_name': site_name, 'ad_unit': ad_unit, 'buying_type': buying_type, 'media_cost': release_amount}
        return cls(release_order_id=release_order_id, items=items)