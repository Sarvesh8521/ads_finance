from pathlib import Path
from fastapi.templating import Jinja2Templates

from server.config import (DATABASE_URL, ACCESS_TOKEN_SECRET_KEY, REFRESH_TOKEN_SECRET_KEY,
                           DEBUG,RESET_TOKEN_SECRET_KEY, CELERY_BROKER_URL, CELERY_BACKEND_URL,
                           REDIS_DB_CACHE_URL, DOCKER_MODE, SMTP_USER, SMTP_PASS, SMTP_HOST, SMTP_PORT,
                           PAGINATION_MODE)


JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
REFRESH_TOKEN_EXPIRE_DAYS = 7
REFRESH_UPDATE_THRESHOLD_DAYS = 2  # Regenerate refresh token if it expires within this time
BASE_DIR = Path(__file__).resolve().parent.parent
TEMPLATE_DIR = BASE_DIR / "templates"
templates = Jinja2Templates(directory=TEMPLATE_DIR)
PDF_DIRECTORY = "pdf/files/"

SECRET_ADMIN_KEY = 'tmqyCp6Na1uX0P5gY0FEDCJKXitka1zD'

MICRO_SCALE = 1_000_000
