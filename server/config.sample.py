# Config
DOCKER_MODE = False
PRODUCTION_MODE = False

if DOCKER_MODE:
    CELERY_BROKER_URL = "redis://redis:6379/0"
    CELERY_BACKEND_URL = "redis://redis:6379/1"
    REDIS_DB_CACHE_URL = "redis://redis:6379/2"
    if PRODUCTION_MODE:
        DEBUG = False
        DATABASE_URL = "postgresql+psycopg2://pravinsolanki:financetool721auburndigisoln5786@db:5432/invoice_app"
    else:
        DEBUG = True
        DATABASE_URL = "postgresql+psycopg2://pravinsolanki:financetool721auburndigisoln5786@db:5432/invoice_app"
else:
    CELERY_BROKER_URL = "redis://127.0.0.1:6379/0"
    CELERY_BACKEND_URL = "redis://127.0.0.1:6379/1"
    REDIS_DB_CACHE_URL = "redis://localhost:6379/2"
    if PRODUCTION_MODE:
        DEBUG = False
        DATABASE_URL = "postgresql+psycopg2://pravinsolanki:financetool721auburndigisoln5786@db:5432/invoice_app"
    else:
        DEBUG = True
        DATABASE_URL = "sqlite:///./server/invoice_app.db"



ACCESS_TOKEN_SECRET_KEY = 'oAMppXFlwC64PJ9wUIftThg60CMaWBFGFuRvcFmhN0ZV669hsRTR2jfLgxDZnnSM'
REFRESH_TOKEN_SECRET_KEY = '1VUsgtoGabSY4049dUEhwKiUSsFVmPhl2WXXb5F0Jsh7QLuQAImrn0otC7ieVJmI'
RESET_TOKEN_SECRET_KEY = 'S6xZkTZlywLQO9NZEOFZFo2wXoTckYPyk3Lj9wumfISBvYXNyfjPNGa3APkqdMdC'
SMTP_USER = 'ads.finance.auburn@gmail.com'
SMTP_PASS = 'youremailpass'
SMTP_HOST = 'smtp.gmail.com'
SMTP_PORT = 587
PAGINATION_MODE = False


def new_secret():
    import string
    import secrets
    alphabet = string.ascii_letters + string.digits
    password = ''.join(secrets.choice(alphabet) for i in range(64))
    return password
