from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from server.settings import DATABASE_URL
from server.base import Base
from apps.invoice import models as invoice_models
from apps.user import models as user_models

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
