from fastapi import Form, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from fastapi import Form
from datetime import date


class EstimateCreate(BaseModel):
    agency_id: int
    advertiser_id: int
    approval_by_id: int
    campaign_name: str
    campaign_start_date: date
    campaign_end_date: date
    business_estimate_item_type: str
    estimate_items: Dict[str, List[str | int]]

    @classmethod
    def as_form(cls, agency_id: int = Form(...), advertiser_id: int = Form(...), approval_by_id: int = Form(...),
                campaign_name: str = Form(...), campaign_start_date: str = Form(...), campaign_end_date: str = Form(...),
                business_estimate_item_type: str = Form(...),
                platform_id: List[int] = Form(default=[], alias="platform_id[]"),
                media_amount: List[float] = Form(default=[], alias="media_amount[]"),
                media_agency_fee_percentage: List[float] = Form(default=[], alias="media_agency_fee_percentage[]"),
                media_agency_fee_fixed: List[float] = Form(default=[], alias="media_agency_fee_fixed[]"),
                retainer_id: List[int] = Form(default=[], alias="retainer_id[]"),
                retainer_amount: List[float] = Form(default=[], alias="retainer_amount[]"),
                retainer_remark: List[str] = Form(default=[], alias="retainer_remark[]"),
                one_time_id: List[int] = Form(default=[], alias="one_time_id[]"),
                one_time_particular: List[str] = Form(default=[], alias="one_time_particular[]"),
                one_time_amount: List[float] = Form(default=[], alias="one_time_amount[]"),

                ):
        if (business_estimate_item_type == 'media'):
            estimate_items = {"platform_id": platform_id, "release_amount": media_amount,
                            "fee_percentage": media_agency_fee_percentage,
                            "fee_fixed": media_agency_fee_fixed}

        elif business_estimate_item_type == 'retainer':
            estimate_items = {"retainer_id": retainer_id, "release_amount": retainer_amount,
                          "retainer_remark": retainer_remark}
        elif business_estimate_item_type == 'one_time':
            estimate_items = {"one_time_id": one_time_id, "one_time_particular": one_time_particular,
                              "release_amount": one_time_amount}
        else:
            raise HTTPException(status_code=400, detail="Bad request.")

        if platform_id == [] and retainer_id == [] and one_time_id == []:
            raise HTTPException(
                status_code=422,
                detail="At least one item must be provided in media, retainer, or one-time items."
            )
        return cls(agency_id=agency_id, advertiser_id=advertiser_id,
                   approval_by_id=approval_by_id, campaign_name=campaign_name,
                   campaign_start_date=campaign_start_date, campaign_end_date=campaign_end_date,
                   estimate_items=estimate_items, business_estimate_item_type=business_estimate_item_type)


class EstimateEdit(BaseModel):
    estimate_id: int
    approval_by_id: int
    agency_id: int
    advertiser_id: int
    campaign_name: str
    campaign_start_date: date
    campaign_end_date: date
    business_estimate_item_type: str
    estimate_items: Dict[str, List[str | int]]

    @classmethod
    def as_form(cls, estimate_id: int = Form(...), agency_id: int = Form(...), advertiser_id: int = Form(...),
                approval_by_id: int = Form(...), campaign_name: str = Form(...),
                campaign_start_date: str = Form(...), campaign_end_date: str = Form(...),
                business_estimate_item_type: str = Form(...),
                platform_id: List[int] = Form(default=[], alias="platform_id[]"),
                media_amount: List[float] = Form(default=[], alias="media_amount[]"),
                media_agency_fee_percentage: List[float] = Form(default=[], alias="media_agency_fee_percentage[]"),
                media_agency_fee_fixed: List[float] = Form(default=[], alias="media_agency_fee_fixed[]"),
                retainer_id: List[int] = Form(default=[], alias="retainer_id[]"),
                retainer_amount: List[float] = Form(default=[], alias="retainer_amount[]"),
                retainer_remark: List[str] = Form(default=[], alias="retainer_remark[]"),
                one_time_id: List[int] = Form(default=[], alias="one_time_id[]"),
                one_time_particular: List[str] = Form(default=[], alias="one_time_particular[]"),
                one_time_amount: List[float] = Form(default=[], alias="one_time_amount[]"),
                ):
        if (business_estimate_item_type == 'media'):
            estimate_items = {"platform_id": platform_id, "release_amount": media_amount,
                            "fee_percentage": media_agency_fee_percentage,
                            "fee_fixed": media_agency_fee_fixed}

        elif business_estimate_item_type == 'retainer':
            estimate_items = {"retainer_id": retainer_id, "release_amount": retainer_amount,
                          "retainer_remark": retainer_remark}
        elif business_estimate_item_type == 'one_time':
            estimate_items = {"one_time_id": one_time_id, "one_time_particular": one_time_particular,
                              "release_amount": one_time_amount}
        else:
            raise HTTPException(status_code=400, detail="Bad request.")

        if platform_id == [] and retainer_id == [] and one_time_id == []:
            raise HTTPException(
                status_code=422,
                detail="At least one item must be provided in media, retainer, or one-time items."
            )
        return cls(estimate_id=estimate_id, agency_id=agency_id, advertiser_id=advertiser_id,
                   approval_by_id=approval_by_id, campaign_name=campaign_name,
                   campaign_start_date=campaign_start_date, campaign_end_date=campaign_end_date,
                   estimate_items=estimate_items, business_estimate_item_type=business_estimate_item_type)
