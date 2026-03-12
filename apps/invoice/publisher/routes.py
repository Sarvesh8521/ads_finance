from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from server.settings import templates
from server.db import get_db
from apps.invoice.publisher import controllers as publisher_controllers
from apps.invoice.publisher.schemas import PublisherCreate

router = APIRouter(tags=["Publisher"])


@router.get("/publishers", response_class=HTMLResponse)
async def get_publishers(request: Request, db: Session = Depends(get_db)):
    publishers = publisher_controllers.get_all_publishers(db)
    context = {
        "request": request,
        "publishers": publishers,
        "active_page": "publishers",
        "role": request.state.user["role"],
        "user": request.state.user
    }
    return templates.TemplateResponse("publisher/publishers.html", context)


@router.get("/publisher/create", response_class=HTMLResponse)
async def create_publisher_form(request: Request):
    return templates.TemplateResponse("publisher/create_publisher.html", {"request": request,
                                                                          "role": request.state.user["role"],
                                                                          "user": request.state.user})


@router.post("/publisher/create", tags=["Publisher"])
def add_publisher(publisher: PublisherCreate = Depends(PublisherCreate.as_form), db: Session = Depends(get_db)):
    publisher_controllers.create_publisher(publisher, db)
    return RedirectResponse(url="/ads-finance/publishers", status_code=303)


@router.post("/publisher/modify/{publisher_id}", tags=["Publisher"])
def modify_publisher(publisher_id: int, publisher: PublisherCreate = Depends(PublisherCreate.as_form),
                     db: Session = Depends(get_db)):
    return publisher_controllers.modify_publisher(publisher_id, publisher, db)