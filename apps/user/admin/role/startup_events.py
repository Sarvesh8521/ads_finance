from fastapi import FastAPI
from sqlalchemy import select
from apps.user.admin.role.roles import ROLES
from apps.user.admin.role.tests import test_roles_id
from apps.user.models import Permission, Role
from server.db import get_db
import logging

logger = logging.getLogger("uvicorn")


def init_role_sync():
    test_roles_id(ROLES)
    db = next(get_db())
    try:
        for role_data in ROLES:
            stmt = select(Permission).where(Permission.code_name.in_(role_data["permissions"]))
            permissions = db.execute(stmt).scalars().all()
            role_obj = db.query(Role).filter(Role.id == role_data["id"],Role.name == role_data["name"]).first()
            if not role_obj:
                db.add(Role(id=role_data["id"], name=role_data["name"], permissions=permissions))
                db.commit()
                print("Role created", role_data["name"])
            else:
                existing_permissions = [perm.code_name for perm in role_obj.permissions]
                if set(existing_permissions) != set(role_data["permissions"]):
                    role_obj.permissions = permissions
                    db.commit()
                    print("Role updated", role_data["name"])
        logger.info("Roles synced with DB")
    finally:
        db.close()


def load_roles_for_app(app: FastAPI):
    db = next(get_db())
    try:
        roles_obj = db.query(Role).all()
        roles = {}
        team_member_role_id = None
        for role in roles_obj:
            if role.name == 'User':
                team_member_role_id = role.id
            roles[role.name] = [permission.code_name for permission in role.permissions]

        app.state.roles = roles                                                # type: ignore[attr-defined]
        app.state.team_member_role_id = team_member_role_id                    # type: ignore[attr-defined]
        logger.info("Roles loaded in app.state")
    finally:
        db.close()


def roles_startup_event(app: FastAPI):
    @app.on_event("startup")
    def on_startup():
        init_role_sync()
        load_roles_for_app(app)
