from fastapi import HTTPException
from sqlalchemy.orm import Session
from apps.invoice.models import AgencyService, Publisher


def get_all_publishers(db: Session):
    publishers = db.query(AgencyService).filter(
        AgencyService.ro_type == 'external', AgencyService.media_hidden_platform_estimate_flag == 0,
        AgencyService.type == 'media').all()
    return [
            {"id": pub.id, "name": pub.name, "address": pub.address, "gstin": pub.gstin}
            for pub in publishers
    ]


def get_ro_vendors(db: Session):
    publishers = db.query(AgencyService.id, AgencyService.name, AgencyService.type).filter(
        AgencyService.media_hidden_platform_estimate_flag == 0).all()
    return [
            {"id": pub.id, "name": pub.name, "type": pub.type}
            for pub in publishers
    ]


def get_publisher_by_id(publisher_id: int, db: Session):
    pub = db.query(AgencyService).filter(AgencyService.id == publisher_id).first()
    if not pub:
        raise HTTPException(status_code=404, detail="Publisher not found")
    return {"id": pub.id, "name": pub.name, "address": pub.address, "gstin": pub.gstin}


def create_publisher(publisher_data, db: Session):
    pub = AgencyService(
        name=publisher_data.name,
        address=publisher_data.address,
        gstin=publisher_data.gstin,
        type="media",
        ro_type="external"
    )
    db.add(pub)
    db.commit()
    db.refresh(pub)
    return {
        "id": pub.id,
        "name": pub.name,
        "address": pub.address,
        "gstin": pub.gstin
    }


def modify_publisher(publisher_id: int, updated_data, db: Session):
    pub = db.query(Publisher).filter(Publisher.id == publisher_id).first()
    if not pub:
        raise HTTPException(status_code=404, detail="Publisher not found")
    pub.name = updated_data.name
    pub.address = updated_data.address
    pub.gstin = updated_data.gstin
    db.commit()
    db.refresh(pub)
    return {
        "id": pub.id,
        "name": pub.name,
        "address": pub.address,
        "gstin": pub.gstin
    }
