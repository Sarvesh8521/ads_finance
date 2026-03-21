from fastapi import FastAPI
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from apps.user.models import Department
from server.db import get_db
import logging

logger = logging.getLogger("uvicorn")


def load_departments_for_app(app: FastAPI):
    db = next(get_db())

    def get_team_lead(team_lead):
        return {
            'id': team_lead.id,
            'name': team_lead.name
        }

    def get_department(dept):
        return {
            'id': dept.id,
            'name': dept.name,
            'team_leads': [ get_team_lead(team_lead) for team_lead in dept.team_leads]
        }
    try:
        departments_from_db = db.query(Department).options(joinedload(Department.team_leads)).all()
        app.state.departments = [get_department(dept) for dept in departments_from_db]  # type: ignore[attr-defined]
        logger.info("Departments loaded in app.state")
    finally:
        db.close()


def departments_startup_event(app: FastAPI):
    @app.on_event("startup")
    def on_startup():
        load_departments_for_app(app)



