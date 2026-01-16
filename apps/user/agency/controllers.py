from sqlalchemy.orm import Session
from apps.user.models import Agency
from apps.user.agency.schemas import AgencyCreate

def create_agency(agency_data: AgencyCreate, db: Session):
    new_agency = Agency(
        name=agency_data.name,
        gstin=agency_data.gstin
    )
    db.add(new_agency)
    db.commit()
    db.refresh(new_agency)
    return new_agency


def get_all_agencies(db: Session):
    return db.query(Agency).all()
