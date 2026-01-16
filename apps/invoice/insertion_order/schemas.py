from pydantic import BaseModel
from fastapi import Form


class InsertionOrderApprovalData(BaseModel):
    insertion_order_id: int
    insertion_order_approval: int   # approved=1; rejected=0

    @classmethod
    def as_form(cls, insertion_order_id: int = Form(...), insertion_order_approval: int = Form(...)):
        return cls(insertion_order_id=insertion_order_id, insertion_order_approval=insertion_order_approval)