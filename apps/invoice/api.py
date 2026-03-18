from fastapi import APIRouter, Depends, Response, Request, HTTPException
from sqlalchemy.orm import Session
from server.db import get_db
from apps.user.services import get_current_user
from apps.invoice.estimate import controllers as estimate_controllers
from apps.invoice.estimate.schemas import EstimateCreate
from apps.invoice.advertiser import controllers as advertiser_controllers
from apps.invoice.advertiser.schemas import AdvertiserCreate
from apps.invoice.publisher import controllers as publisher_controllers
from apps.invoice.publisher.schemas import PublisherCreate
from apps.invoice.release_order import controllers as ro_controllers


router = APIRouter(tags=["Invoice"], dependencies=[Depends(get_current_user)])


@router.get("/estimates")
def get_estimates(request: Request, db: Session = Depends(get_db)):
    estimates = estimate_controllers.get_estimates(request.state.user, db)
    return estimates


@router.get("/estimate/view/{estimate_id}")
def get_estimate(estimate_id: int, request: Request, db: Session = Depends(get_db)):
    estimate = estimate_controllers.get_estimate(estimate_id, request.state.user, db)
    return estimate


@router.post("/estimate/create")
def create_estimate(estimate: EstimateCreate, request: Request, db: Session = Depends(get_db)):
    estimate_obj = estimate_controllers.create_estimate(estimate, request.state.user, db)
    return estimate_obj


@router.post("/estimate/approve/{estimate_id}")
def approve_estimate(estimate_id: int, request: Request, db: Session = Depends(get_db)):
    estimate_obj = estimate_controllers.approve_estimate(estimate_id, request.state.user, db)
    return estimate_obj


@router.post("/estimate/reject/{estimate_id}")
def reject_estimate(estimate_id: int, request: Request, db: Session = Depends(get_db)):
    estimate_obj = estimate_controllers.reject_estimate(estimate_id, request.state.user, db)
    return estimate_obj


@router.get("/advertisers")
def get_advertisers(request: Request, db: Session = Depends(get_db)):
    return advertiser_controllers.get_all_advertisers(db)


@router.post("/advertiser/create", tags=["Advertiser"])
def add_advertiser(advertiser: AdvertiserCreate, db: Session = Depends(get_db)):
    return advertiser_controllers.create_advertiser(advertiser, db)


@router.get("/advertiser/{advertiser_id}", tags=["Advertiser"])
def read_advertiser(advertiser_id: int, db: Session = Depends(get_db)):
    return advertiser_controllers.get_advertiser_by_id(advertiser_id, db)


@router.post("/advertiser/modify/{advertiser_id}", tags=["Advertiser"])
def modify_advertiser(advertiser_id: int, advertiser: AdvertiserCreate, db: Session = Depends(get_db)):
    return advertiser_controllers.modify_advertiser(advertiser_id, advertiser, db) 


@router.get("/publishers", tags=["Publisher"])
def get_publishers(db: Session = Depends(get_db)):
    return publisher_controllers.get_all_publishers(db)


@router.get("/publisher/{publisher_id}", tags=["Publisher"])
def get_publisher(publisher_id: int, db: Session = Depends(get_db)):
    return publisher_controllers.get_publisher_by_id(publisher_id, db)


@router.post("/publisher/create", tags=["Publisher"])
def create_publisher(publisher: PublisherCreate, db: Session = Depends(get_db)):
    return publisher_controllers.create_publisher(publisher, db)


@router.post("/publisher/modify/{publisher_id}", tags=["Publisher"])
def modify_publisher(publisher_id: int, publisher: PublisherCreate, db: Session = Depends(get_db)):
    return publisher_controllers.modify_publisher(publisher_id, publisher, db)


@router.get("/release-orders", tags=["Release Order"])
def get_release_orders(request: Request, db: Session = Depends(get_db)):
    return ro_controllers.get_release_orders(request.state.user, db)


@router.get("/estimate/view/{estimate_id}")
async def get_record(estimate_id: int, request: Request, db: Session = Depends(get_db)):
    record = estimate_controllers.get_estimate(estimate_id, request.state.user, db)
    return record
