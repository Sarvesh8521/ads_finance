from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from server.settings import DEBUG, templates
from apps.web.login.routes import router as web_login_router
from apps.web.routes import router as web_router
from apps.web.admin.routes import router as web_admin_router
from apps.user.admin.permission.startup_events import permissions_startup_event
from apps.user.admin.role.startup_events import roles_startup_event
from apps.invoice.agency_service.startup_events import agency_services_startup_event
from apps.user.department.startup_events import departments_startup_event
from apps.helpers.http_exception_handler import http_exception_handler
from apps.helpers.create_db_migration import check_migration_for_create_db
from apps.web.user.routes import router as web_user_router
from apps.web.user.department.routes import router as department_router




check_migration_for_create_db()
app = FastAPI(debug=DEBUG)
app.mount("/static", StaticFiles(directory="static"), name="static")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update for security in production
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(SessionMiddleware, secret_key="your_secret_key")


if DEBUG:
    # Rest API Routers
    from apps.user.routes import router as user_router
    from apps.user.admin.routes import router as admin_router
    from apps.user.login.routes import router as login_router
    from apps.invoice.routes import router as invoice_router
    app.include_router(user_router, prefix="/api")
    app.include_router(admin_router, prefix="/api")
    app.include_router(login_router, prefix="/api")
    app.include_router(invoice_router, prefix="/api")


# HTML Response Routers
app.include_router(web_login_router)
app.include_router(web_router)
app.include_router(web_admin_router)
app.include_router(web_user_router)
app.include_router(department_router)



# 404
http_exception_handler(app)

# startup events
try:
    permissions_startup_event(app)
    roles_startup_event(app)
    agency_services_startup_event(app)
    departments_startup_event(app)
except:
    pass




