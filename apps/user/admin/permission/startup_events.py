from fastapi import FastAPI
from sqlalchemy.orm import Session
from apps.user.admin.permission.tests import test_permissions_id, test_permissions_sync, test_route_permissions_lookup
from apps.user.admin.permission.route_permissions_lookup import ROUTE_PERMISSIONS_LOOKUP
from apps.user.admin.permission.services import normalize_path
from apps.user.admin.permission.permissions import PERMISSIONS
from apps.user.models import Permission
from server.db import get_db
import logging

logger = logging.getLogger("uvicorn")


def sync_permissions_to_db(db: Session):
    for perm in PERMISSIONS:
        existing = db.query(Permission).filter_by(id=perm["id"]).first()
        if not existing:
            print(perm)
            db.add(Permission(
                code_name=perm["code_name"],
                description=perm["description"]
            ))
            db.commit()
        else:
            modified = False
            if existing.code_name != perm["code_name"]:
                existing.code_name = perm["code_name"]
                modified = True
            if existing.description != perm["description"]:
                existing.description = perm["description"]
                modified = True
            if modified:
                db.commit()
                db.refresh(existing)


def init_permission_sync():
    test_permissions_id(PERMISSIONS)
    test_permissions_sync(PERMISSIONS)
    logger.info("Permissions test passed")
    db = next(get_db())
    try:
        sync_permissions_to_db(db)
        logger.info("Permissions synced with DB")
    finally:
        db.close()


def load_permissions_for_app(app: FastAPI):
    db = next(get_db())
    try:
        permissions_from_db = db.query(Permission.code_name).all()
        app.state.permissions = {p.code_name for p in permissions_from_db}  # type: ignore[attr-defined]
        logger.info("Permissions loaded in app.state")
    finally:
        db.close()


def init_route_permissions_lookup(app: FastAPI):
    normalized_lookup = {normalize_path(k): v for k, v in ROUTE_PERMISSIONS_LOOKUP.items()}
    test_route_permissions_lookup(normalized_lookup, app)
    app.state.route_permissions_lookup = normalized_lookup   # type: ignore[attr-defined]


def permissions_startup_event(app: FastAPI):
    @app.on_event("startup")
    def on_startup():
        init_permission_sync()
        load_permissions_for_app(app)
        init_route_permissions_lookup(app)



