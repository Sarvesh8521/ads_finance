from apps.user.models import Department
from sqlalchemy.orm import Session
from apps.user.models import User


def get_departments(db: Session):
    departments = db.query(Department.id, Department.name).all()
    return departments


def get_department_by_id(dept_id, db: Session):
    return db.query(Department).filter(Department.id == dept_id).first()


def create_department(form, db: Session):
    name = form.get("name")
    if not name or not name.strip():
        raise ValueError("Department name is required")
    # Optional: check for duplicates
    existing = db.query(Department).filter(Department.name == name.strip()).first()
    if existing:
        raise ValueError("Department with this name already exists")
    
    department = Department(name=name.strip())
    team_lead_ids = form.getlist("team_lead_ids[]")
    if team_lead_ids:
        team_leads = db.query(User).filter(User.id.in_(team_lead_ids)).all()
        department.team_leads = team_leads
        
    db.add(department)
    db.commit()
    db.refresh(department)
    return department


def update_department(department, form, db: Session):
    name = form.get("name")
    if not name or not name.strip():
        raise ValueError("Department name is required")
    #: prevent duplicate names
    existing = db.query(Department).filter(Department.name == name.strip(), Department.id != department.id).first()
    if existing:
        raise ValueError("Another department with this name already exists")
    
    team_lead_ids = form.getlist("team_lead_ids[]")
    if team_lead_ids:
        team_leads = db.query(User).filter(User.id.in_(team_lead_ids)).all()
        department.team_leads = team_leads
    else:
        department.team_leads = []
        
    department.name = name.strip()
    db.commit()
    db.refresh(department)
    return department

def get_departments(db: Session):
    departments = db.query(Department.id, Department.name).all()
    return departments
