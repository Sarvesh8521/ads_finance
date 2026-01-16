import traceback
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from server.settings import templates


def http_exception_handler(app: FastAPI):
    @app.exception_handler(StarletteHTTPException)
    async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
        tb_lines = traceback.format_exc().splitlines()
        default_messages = {
            404: "Page Not Found",
            403: "Forbidden",
            401: "Unauthorized",
            500: "Internal Server Error",
            400: "Bad Request",
        }
        context = {
            "request": request,
            "status_code": exc.status_code,
            "message": str(exc.detail) if exc.detail else default_messages.get(exc.status_code, "An error occurred"),
            "traceback": tb_lines if app.debug else [],
        }
        return templates.TemplateResponse("exceptions/exception.html", context, status_code=exc.status_code)

