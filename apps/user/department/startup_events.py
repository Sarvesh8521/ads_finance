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
        non_cs_departments = {}
        cs_departments = {}
        for dept in departments_from_db:
            if dept.name == 'Customer Service':
                cs_departments[dept.id] = {'id': dept.id, 'name': dept.name}
            else:
                non_cs_departments[dept.id] = {'id': dept.id, 'name': dept.name}
        app.state.non_cs_departments = non_cs_departments                              # type: ignore[attr-defined]
        app.state.cs_departments = cs_departments                                      # type: ignore[attr-defined]
        logger.info("Departments loaded in app.state")
    finally:
        db.close()


def departments_startup_event(app: FastAPI):
    @app.on_event("startup")
    def on_startup():
        load_departments_for_app(app)



