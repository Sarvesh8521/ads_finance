from fastapi import Request, HTTPException
from sqlalchemy.future import select
from sqlalchemy.orm import joinedload, Session
from passlib.context import CryptContext
from apps.user.models import User, Role, Permission, Agency
from apps.user.models import Department
from apps.user.models import Permission
from apps.web.user.schemas import CreateUserSchema


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_users(db):
    return db.query(User).all()


def get_permissions_data(db: Session):
    return db.query(Permission).all()


def get_permission_by_id(permission_id: int, db: Session):
    return db.query(Permission).filter(Permission.id == permission_id).first()

def create_permission(permission_data, db):
    permission = Permission(**permission_data.dict())
    db.add(permission)
    db.commit()
    db.refresh(permission)
    return permission


def update_permission_by_id(permission_id: int, update_data, db):
    permission = db.query(Permission).filter(Permission.id == permission_id).first()
    if not permission:
        return None
    permission.code_name = update_data.code_name
    permission.name = update_data.name
    db.commit()
    return permission


def get_roles(db):
    return db.query(Role).options(joinedload(Role.permissions)).all()


def create_role(role, db):
    if db.query(Role).filter(Role.name == role.name).first():
        raise HTTPException(status_code=400, detail="Role name already exist")
    if len(role.permissions):
        stmt = select(Permission).where(Permission.code_name.in_(role.permissions))
        permissions = db.scalars(stmt).all()
        new_role = Role(name=role.name, permissions=permissions)
    else:
        new_role = Role(name=role.name)
    db.add(new_role)
    db.commit()
    db.refresh(new_role)
    return {"message": "Role created", "role_id": new_role.id,
            "role_name": role.name, "permissions": role.permissions}


def modify_role_permissions(role, db):
    modify_role = db.query(Role).filter(Role.id == role.role_id).first()
    if not modify_role:
        raise HTTPException(status_code=204, detail="Role name does not exist")
    stmt = select(Permission).where(Permission.code_name.in_(role.permissions))
    permissions = db.scalars(stmt).all()
    modify_role.name = role.name
    modify_role.permissions = permissions
    db.commit()
    db.refresh(modify_role)
    return {"message": "Role modified", "role_id": modify_role.id,
            "role_name": role.name, "permissions": role.permissions}


def get_user_form_context(user, db):
    roles = get_roles(db)
    agencies = db.query(Agency).all()
    departments = db.query(Department).all()
    if user:
        user.agency_ids = [agency.id for agency in user.agencies] if user.agencies else []
    
    return {
        "roles": roles,
        "agencies": agencies,
        "departments": departments,
        "user": user
    }


def get_superuser_role_id(db: Session) -> int:
    super_role = db.query(Role).filter(Role.name == "super_user").first()
    return super_role.id if super_role else None


def create_user_from_form(form, db):
    agency_ids = form.getlist("agency_ids")
    is_active = "is_active" in form
    is_superuser = "is_superuser" in form
    is_staff = "is_staff" in form

    default_password = "KktxipK9KDvikrPR" #default password
    hashed_password = pwd_context.hash(default_password) 

    user = User(
        name=form.get("name"),
        email=form.get("email"),
        password_hash=hashed_password, 
        role_id=form.get("role_id"),
        is_active=is_active,
        is_superuser=is_superuser,
        is_staff=is_staff,
    )
    dept = form.get("department_id")
    role_obj = db.query(Role).filter(Role.id == int(form.get("role_id"))).first()
    if role_obj and role_obj.name in ("Team Lead", "User") and not dept:
        raise HTTPException(status_code=400, detail="Department is required for Team Lead or User role")     
    if dept:
        user.department_id = int(dept)
    db.add(user)
    db.flush()

    if agency_ids:
        agencies = db.query(Agency).filter(Agency.id.in_(agency_ids)).all()
        user.agencies = agencies

    db.commit()
    db.refresh(user)
    print("Selected Agencies:", [a.name for a in user.agencies])
    return user

    

def update_user_from_form(user, form, db):
    agency_ids = form.getlist("agency_ids")
    is_active = "is_active" in form
    is_superuser = "is_superuser" in form
    is_staff = "is_staff" in form
    dept = form.get("department_id")
    user.department_id = int(dept) if dept else None


    print(" Updating User:", user.id)
    print("Submitted Role ID (raw):", form.get("role_id"))

    try:
        user.role_id = int(form.get("role_id"))
        print("Parsed Role ID (int):", user.role_id)
    except Exception as e:
        print(" Failed to parse role_id:", e)
    role_obj = db.query(Role).filter(Role.id == user.role_id).first()
    if role_obj and role_obj.name in ("Team Lead", "User") and not form.get("department_id"):
        raise HTTPException(
            status_code=400,
            detail="Department is required for users with this role"
        )

    user.name = form.get("name")
    user.email = form.get("email")
    user.is_active = is_active
    user.is_superuser = is_superuser
    user.is_staff = is_staff

    if agency_ids:
        agencies = db.query(Agency).filter(Agency.id.in_(agency_ids)).all()
        user.agencies = agencies
    else:
        user.agencies = []

    db.commit()
    db.refresh(user)

    print(" Role ID after commit:", user.role_id)
    return user


def create_user_from_schema(user_data: CreateUserSchema, db, request):
    user = User(
        name=user_data.name,
        email=user_data.email,
        password_hash=pwd_context.hash("KktxipK9KDvikrPR"),
        role_id=user_data.role_id,
        registered_by = request.state.user["id"]

    )
    db.add(user)
    db.flush()

    if user_data.agency_ids:
        agencies = db.query(Agency).filter(Agency.id.in_(user_data.agency_ids)).all()
        user.agencies = agencies

    db.commit()
    db.refresh(user)
    return user

