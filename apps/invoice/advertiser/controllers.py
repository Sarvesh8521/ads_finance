from fastapi import HTTPException
from sqlalchemy.orm import Session
from apps.invoice.models import Advertiser


def get_all_advertisers(db: Session):
    advertisers = db.query(Advertiser).all()
    return [
        {
            "id": adv.id,
            "name": adv.name,
            "address": adv.address,
            "gstin": adv.gstin
        }
        for adv in advertisers
    ]


def get_advertiser_by_id(advertiser_id: int, db: Session):
    advertiser = db.query(Advertiser).filter(Advertiser.id == advertiser_id).first()
    if not advertiser:
        raise HTTPException(status_code=404, detail="Advertiser not found")
    return {
        "id": advertiser.id,
        "name": advertiser.name,
        "address": advertiser.address,
        "gstin": advertiser.gstin
    }

def create_advertiser(advertiser_data, db: Session):
    new_adv = Advertiser(
        name=advertiser_data.name,
        address=advertiser_data.address,
        gstin=advertiser_data.gstin
    )
    db.add(new_adv)
    db.commit()
    db.refresh(new_adv)
    return {
        "id": new_adv.id,
        "name": new_adv.name,
        "address": new_adv.address,
        "gstin": new_adv.gstin
    }

def modify_advertiser(advertiser_id: int, advertiser_data, db: Session):
    advertiser = db.query(Advertiser).filter(Advertiser.id == advertiser_id).first()
    if not advertiser:
        raise HTTPException(status_code=404, detail="Advertiser not found")
    advertiser.name = advertiser_data.name
    advertiser.address = advertiser_data.address
    advertiser.gstin = advertiser_data.gstin
    db.commit()
    db.refresh(advertiser)
    return {
        "id": advertiser.id,
        "name": advertiser.name,
        "address": advertiser.address,
        "gstin": advertiser.gstin
    }