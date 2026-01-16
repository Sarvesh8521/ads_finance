from fastapi import FastAPI
from apps.invoice.agency_service.agency_services import AGENCY_SERVICES
from apps.invoice.agency_service.tests import test_agency_services_id
from apps.invoice.models import AgencyService
from server.db import get_db
import logging

logger = logging.getLogger("uvicorn")


def init_agency_service_sync():
    test_agency_services_id(AGENCY_SERVICES)
    db = next(get_db())
    try:
        for agency_service in AGENCY_SERVICES:
            agency_service_obj = db.query(AgencyService).filter(AgencyService.id == agency_service["id"]).first()
            if not agency_service_obj:
                agency_service_obj = AgencyService(
                    id=agency_service["id"], name=agency_service["name"], type=agency_service["type"],
                    ro_type=agency_service["ro_type"], estimate_hidden=agency_service["estimate_hidden"],
                    media_hidden_platform_estimate_flag=agency_service.get("media_hidden_platform_estimate_flag", 0),
                )
                if agency_service.get("address", None):
                    agency_service_obj.address = agency_service.get("address")
                if agency_service.get("gstin", None):
                    agency_service_obj.gstin = agency_service.get("gstin")
                db.add(agency_service_obj)
                db.commit()
                print("created", agency_service)
            else:
                if (agency_service_obj.name != agency_service["name"] or
                        agency_service_obj.type != agency_service["type"] or
                        agency_service_obj.ro_type != agency_service["ro_type"]):
                    agency_service_obj.name = agency_service["name"]
                    agency_service_obj.type = agency_service["type"]
                    agency_service_obj.ro_type = agency_service["ro_type"]
                    agency_service_obj.media_hidden_platform_estimate_flag = agency_service.get(
                        "media_hidden_platform_estimate_flag", 0)
                    db.commit()
                    print("updated", agency_service)
        logger.info("Agency Services synced with DB")
    finally:
        db.close()


def load_agency_services_for_app(app: FastAPI):
    db = next(get_db())
    try:
        agency_services_obj = db.query(AgencyService.id, AgencyService.name, AgencyService.type,
                                       AgencyService.estimate_hidden,
                                       AgencyService.media_hidden_platform_estimate_flag).all()
        estimate_creation_view_agency_services = []
        ro_creation_view_agency_services = []
        for agency_service_obj in agency_services_obj:
            agency_service = {
                "id": agency_service_obj.id, "name": agency_service_obj.name, "type": agency_service_obj.type,}
            if agency_service_obj.estimate_hidden == 0:
                estimate_creation_view_agency_services.append(agency_service)

            if agency_service_obj.type == "media" and agency_service_obj.media_hidden_platform_estimate_flag == 0:
                ro_creation_view_agency_services.append(agency_service)

        app.state.estimate_creation_view_agency_services = estimate_creation_view_agency_services   # type: ignore[attr-defined]
        app.state.ro_creation_view_agency_services = ro_creation_view_agency_services               # type: ignore[attr-defined]
        logger.info("Agency services loaded in app.state")
    finally:
        db.close()



def agency_services_startup_event(app: FastAPI):
    @app.on_event("startup")
    def on_startup():
        init_agency_service_sync()
        load_agency_services_for_app(app)
