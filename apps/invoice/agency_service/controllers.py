from fastapi import HTTPException
from sqlalchemy.orm import Session
from apps.invoice.models import AgencyService  # adjust if needed


def get_estimate_agency_services(db: Session):
    agency_service_obj = db.query(
        AgencyService.id, AgencyService.name, AgencyService.type).filter(AgencyService.estimate_hidden == 0)
    agency_services = [
        {
            "id": agency_services.id,
            "name": agency_services.name,
            "type": agency_services.type,
        }
        for agency_services in agency_service_obj
    ]
    return agency_services


def get_media_vendor_ids(db: Session):
    agency_services = db.query(
        AgencyService.id, AgencyService.name).filter(AgencyService.type == "media",
                                                     AgencyService.media_hidden_platform_estimate_flag==0)
    return agency_services