import pandas as pd
from pathlib import Path
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from passlib.context import CryptContext
from server.db import DATABASE_URL
from server.db import get_db
from server.settings import DEBUG
from apps.user import models as user_models
from apps.invoice import models as invoice_models
from apps.user.admin.role.startup_events import init_role_sync
from apps.user.admin.permission.startup_events import init_permission_sync
from apps.invoice.agency_service.startup_events import  init_agency_service_sync


def create_permissions(perm_data):
    db = next(get_db())
    perm_obj = db.query(user_models.Permission).filter_by(code_name=perm_data['code_name']).first()
    if not perm_obj:
        perm_obj = user_models.Permission(
            code_name=perm_data['code_name'],
            description=perm_data['description']
        )
        db.add(perm_obj)
        db.commit()
        db.refresh(perm_obj)
    print(perm_obj.id, perm_obj.code_name)
    db.close()

    print(f"Permission created - {perm_data['code_name']}")
    return perm_obj


def create_or_modify_role(role_data):
    db = next(get_db())
    role_obj = db.query(user_models.Role).filter_by(name=role_data["name"]).first()
    if not role_obj:
        code_names = role_data.get("permission_code_names", [])
        if len(code_names):
            stmt = select(user_models.Permission).where(user_models.Permission.code_name.in_(code_names))
            result = db.execute(stmt)
            permissions = result.scalars().all()
            role_obj = user_models.Role(name=role_data["name"], permissions=permissions)
        else:
            role_obj = user_models.Role(name=role_data["name"])
        db.add(role_obj)
        db.commit()
        db.refresh(role_obj)
        print(f"Role created - {role_data['name']}")
    db.close()
    return role_obj


def create_user(user_data):
    db = next(get_db())
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    user_obj = db.query(user_models.User).filter_by(email=user_data["email"]).first()
    department_name = user_data.get('department', None)
    department_obj = None
    if department_name:
        department_obj = (
            db.query(user_models.Department)
            .filter(user_models.Department.name == department_name).first()
        )

    if not user_obj:
        role_obj = db.query(user_models.Role).filter_by(name=user_data["role"]).first()
        hashed_password = pwd_context.hash(user_data["password"])
        user_obj = user_models.User(
            name=user_data["name"],
            email=user_data["email"],
            password_hash=hashed_password,
            role_id=role_obj.id,
            is_active=1,
            is_superuser=user_data.get("is_superuser", 0)
        )
        if department_obj:
            user_obj.department = department_obj
        db.add(user_obj)
        db.commit()
        db.refresh(user_obj)
        print(f"User created - {user_data['name']}")
    else:
        if department_obj:
            if user_obj.department_id != department_obj.id:
                user_obj.department = department_obj
                db.commit()
                db.refresh(user_obj)
                print(f"User Department updated - {user_data['name']}")
    db.close()
    return user_obj


def create_superuser():
    from server.super_user_config import SUPER_ADMIN_EMAIL, SUPER_ADMIN_PASSWORD, SUPER_ADMIN_NAME
    name = SUPER_ADMIN_NAME
    email = SUPER_ADMIN_EMAIL
    passwd = SUPER_ADMIN_PASSWORD

    superuser = create_user({'name': name,
                             'email': email,
                             'password': passwd,
                             'role': 'Super Admin',
                             'is_superuser': 1})


def create_department(department_data):
    db = next(get_db())
    department_name = department_data.get('name')
    team_lead_emails = department_data.get('team_lead_emails')
    team_leads = []
    for user_email in team_lead_emails:
        user_obj = db.query(user_models.User).filter_by(email=user_email).first()
        if user_obj:
            team_leads.append(user_obj)

    department_obj = db.query(user_models.Department).filter_by(name=department_name).first()
    if not department_obj:
        department_obj = user_models.Department(name=department_name, team_leads=team_leads)
        db.add(department_obj)
        db.commit()
        db.refresh(department_obj)
        print(f"Department created - {department_name}")
    db.close()
    return department_obj


def create_dummy_users():
    from server.super_user_config import SUPER_ADMIN_NAME
    dummy_users = [
        {"name": "Apurv", "role": "User", "email": "apurv@auburnsolutions.com"},
        {"name": "Divya", "role": "User", "email": "divya@auburnsolutions.com"},
        {"name": "Keshav", "role": "User", "email": "keshav@auburnsolutions.com"},
        {"name": "Kaushal", "role": "User", "email": "kaushal@auburnsolutions.com"},
        {"name": "Apeksha", "role": "User", "email": "apeksha@auburnsolutions.com"},
        {"name": "Joe", "role": "User", "email": "joe@auburnsolutions.com"},
        {"name": "Vivek", "role": "User", "email": "vivek@auburnsolutions.com"},

        {"name": "Mohit Arora", "role": "Team Lead", "email": "mohit@auburnsolutions.com",},
        {"name": "Aditya", "role": "Team Lead", "email": "aditya@auburnsolutions.com"},
        {"name": "Vikrant", "role": "Team Lead", "email": "vikrant@auburnsolutions.com"},
        {"name": "Arshad", "role": "Team Lead", "email": "arshad@auburnsolutions.com", },
        {"name": "Roomana", "role": "Team Lead", "email": "roomana@auburnsolutions.com",},
        {"name": "Anish", "role": "Team Lead", "email": "anish@auburnsolutions.com",},
        {"name": "Shantanu", "role": "Team Lead", "email": "shantanu@auburnsolutions.com",},
        {"name": "Lalit Kataria", "role": "Team Lead", "email": "lalit@auburnsolutions.com",},

        {"name": "Finance", "role": "Finance", "email": "accounts@auburnsolutions.com"},
        {"name": "Admin", "role": "Admin", "email": "admin@auburnsolutions.com"},
    ]

    for user in dummy_users:
        create_or_modify_role({'name': user['role']})
        create_user({'name': user.get('name', SUPER_ADMIN_NAME),
                     'email': user['email'],
                     'password': 'KktxipK9KDvikrPR',
                     'role': user['role'],
                     'is_superuser': 0,
                     'department': user.get('department', None)})

    departments = [
        {
            "name": "Media",
            "team_lead_emails": [
                "aditya@auburnsolutions.com", "vikrant@auburnsolutions.com", "arshad@auburnsolutions.com",
            ],
        },
        {
            "name": "Tech",
            "team_lead_emails": [
                "mohit@auburnsolutions.com",
            ]
        },
        {
            "name": "Creative & Content",
            "team_lead_emails": [
                "anish@auburnsolutions.com", "shantanu@auburnsolutions.com",
            ]
        },
        {
            "name": "SEO",
            "team_lead_emails": [
                "lalit@auburnsolutions.com",
            ]
        },
        {
            "name": "Social Influencer",
            "team_lead_emails": [
                "roomana@auburnsolutions.com", "shantanu@auburnsolutions.com",
            ]
        },
    ]
    for department_name in departments:
        create_department(department_name)


def create_advertiser(name, address, gstin):
    db = next(get_db())
    advertiser = db.query(invoice_models.Advertiser).filter_by(name=name).first()
    if not advertiser:
        advertiser = invoice_models.Advertiser(name=name, address=address, gstin=gstin)
        db.add(advertiser)
        db.commit()
        db.refresh(advertiser)
        print(f"Advertiser created - {name}")
    db.close()
    return advertiser


def create_publisher(name, address, gstin):
    db = next(get_db())
    publisher = db.query(invoice_models.AgencyService).filter_by(name=name).first()
    if not publisher:
        publisher = invoice_models.AgencyService(name=name, address=address, gstin=gstin, type="media")
        db.add(publisher)
        db.commit()
        db.refresh(publisher)
        print(f"AgencyService created - {name}")
    db.close()
    return publisher


def create_dummy_advertisers():
    create_advertiser("Acme Corp", "123 Main Street, City", "29ABCDE1234F1Z5")


def create_from_client_list_1():
    filepath = "files/client_list_1_cleaned.xlsx"
    if not Path(filepath).exists():
        print('path does not exist')
        return
    df = pd.read_excel(filepath)
    df = df[~df['GSTIN/UIN'].isin(['EXPORT', 'Unregistered Dealer']) & df['GSTIN/UIN'].notna()]
    for i in range(0, df.shape[0]):
        create_advertiser(str(df.iloc[i][0]), str(df.iloc[i][1]), str(df.iloc[i][2]))


if __name__ == "__main__":
    # create permissions, roles, agency services from startup events
    init_permission_sync()
    init_role_sync()
    init_agency_service_sync()
    create_superuser()
    create_from_client_list_1()
    if DEBUG:
        create_dummy_users()

