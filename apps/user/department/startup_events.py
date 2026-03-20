from fastapi import FastAPI
from sqlalchemy.orm import Session
from apps.user.models import Department
from server.db import get_db
import logging

logger = logging.getLogger("uvicorn")


def load_departments_for_app(app: FastAPI):
    db = next(get_db())
    try:
        departments_from_db = db.query(Department.id, Department.name).all()
        logger.info("Departments loaded in app.state")
    finally:
        db.close()


def departments_startup_event(app: FastAPI):
    @app.on_event("startup")
    def on_startup():
        load_departments_for_app(app)



