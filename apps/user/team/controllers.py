from apps.user.models import User, Role
from sqlalchemy.orm import Session


def get_team_leads(db: Session):
    team_leads = db.query(User.id, User.name).join(Role).filter(Role.name == 'Team Lead').all()
    return team_leads
