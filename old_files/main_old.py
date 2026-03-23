
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from fastapi import Cookie, Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from sqlalchemy import func, cast,Integer


from database import SessionLocal
from models import User, Estimate
from celery_instance import generate_pdf_task

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "templates"
templates = Jinja2Templates(directory=TEMPLATE_DIR)

app.mount("/static", StaticFiles(directory="static"), name="static")

load_dotenv()
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

if not SECRET_KEY:
    raise ValueError("SECRET_KEY is not set! Set it in the environment variables.")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: Optional[str] = Cookie(None, alias="access_token")):
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        role = payload.get("role")
        if email is None or role is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        db = SessionLocal()
        user = db.query(User).filter(User.email == email).first()
        db.close()
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return {"id": user.id, "email": user.email, "role": user.role}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode["exp"] = expire
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    token = request.cookies.get("access_token")
    return RedirectResponse(url="/ads-finance/login" if not token else "/dashboard")

@app.get("/login", response_class=HTMLResponse)
async def login_get(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": None})

@app.post("/login")
async def login_post(request: Request, email: str = Form(...), password: str = Form(...)):
    db = SessionLocal()
    user = db.query(User).filter(User.email == email).first()
    db.close()
    if not user or not pwd_context.verify(password, user.password_hash):
        return templates.TemplateResponse("login.html", {"request": request, "error": "Invalid credentials"})
    token = create_access_token(data={"sub": email, "role": user.role})
    response = RedirectResponse(url="/ads-finance/dashboard", status_code=303)
    response.set_cookie(key="access_token", value=token, httponly=True, samesite="Lax")
    response.set_cookie(key="user_role", value=user.role, httponly=False, samesite="Lax")
    return response

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/ads-finance/login", status_code=303)
    response.delete_cookie("access_token")
    return response

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user: dict = Depends(get_current_user)):
    db = SessionLocal()
    estimates_query = db.query(Estimate).order_by(Estimate.status.asc(), Estimate.estimate_date.desc())
    
    if user["role"] == "User":
        estimates_query = estimates_query.filter(Estimate.created_by_id == user["id"])
    
    estimates = estimates_query.all()
    db.close()
    
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "user": user,  
            "role": user["role"],
            "estimates": estimates
        }
    )


@app.get("/estimates", response_class=HTMLResponse)
async def estimates_page(request: Request, user: dict = Depends(get_current_user)):
    db = SessionLocal()
    all_estimates = db.query(Estimate).all()
    db.close()
    return templates.TemplateResponse("estimates.html", {"request": request, "active_page": "estimates", "role": user["role"], "estimates": all_estimates})

@app.get("/estimates/new", response_class=HTMLResponse)
async def create_estimate_form(request: Request, user: dict = Depends(get_current_user)):
    return templates.TemplateResponse("create_estimate.html", {"request": request, "role": user["role"]})


@app.get("/approvals", response_class=HTMLResponse)
async def approval_dashboard(request: Request, user: dict = Depends(get_current_user)):
    if user["role"] not in ["Admin", "Team Lead", "Finance"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    db = SessionLocal()
    pending = db.query(Estimate).filter(Estimate.status == "pending").all()
    db.close()
    return templates.TemplateResponse("approvals.html", {"request": request, "estimates": pending, "role": user["role"]})

@app.post("/estimates/create")
async def create_estimate(
    advertiser_name: str = Form(...),
    campaign_name: str = Form(...),
    brand_name: str = Form(...),
    campaign_start: str = Form(...),
    campaign_end: str = Form(...),
    advertiser_address: str = Form(...),
    gstin: str = Form(...),
    campaign_amount: float = Form(...),
    services_cost: float = Form(...),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user)
):
    start_date = datetime.strptime(campaign_start, "%Y-%m-%d").date()
    end_date = datetime.strptime(campaign_end, "%Y-%m-%d").date()

    # Finance role skips approval and sets date
    status = "approved" if user["role"] == "Finance" else "pending"
    estimate_date = datetime.utcnow() if status == "approved" else None

    new_estimate = Estimate(
        advertiser_name=advertiser_name,
        campaign_name=campaign_name,
        brand_name=brand_name,
        campaign_start=start_date,
        campaign_end=end_date,
        advertiser_address=advertiser_address,
        gstin=gstin,
        campaign_amount=campaign_amount,
        services_cost=services_cost,
        status=status,
        estimate_date=estimate_date,
        created_by_id=user["id"]
    )

    db.add(new_estimate)
    db.commit()
    db.refresh(new_estimate)

    # Trigger PDF generation if auto-approved
    if status == "approved":
        generate_pdf_task.delay(new_estimate.id)

    return RedirectResponse(url="/ads-finance/estimates", status_code=303)


@app.post("/estimates/approve/{estimate_id}")
async def approve_estimate(estimate_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    if user["role"] not in ["Team Lead", "Finance"]:
        raise HTTPException(status_code=403, detail="Permission denied")

    estimate = db.query(Estimate).filter(Estimate.id == estimate_id).first()
    if not estimate:
        raise HTTPException(status_code=404, detail="Estimate not found")

    if estimate.status == "approved":
        raise HTTPException(status_code=400, detail="Already approved")

    current_year = datetime.utcnow().year

    last_serial = (
        db.query(func.max(cast(func.split_part(Estimate.estimate_number, '/', 4), Integer)))
        .filter(Estimate.estimate_number.like(f'ADS/EST/{datetime.utcnow().year}/%'))
        .scalar()
    )

    next_serial = (last_serial or 0) + 1

    estimate.estimate_number = f"ADS/EST/{current_year}/{next_serial:04d}"
    estimate.estimate_date = datetime.utcnow()
    estimate.status = "approved"

    db.commit()
    db.refresh(estimate)
    generate_pdf_task.delay(estimate.id)

    return {"message": "Estimate approved and PDF generated", "estimate_id": estimate.id, "estimate_number": estimate.estimate_number}

@app.post("/estimates/reject/{estimate_id}")
async def reject_estimate(estimate_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    if user["role"] not in ["Finance", "Team Lead"]:
        raise HTTPException(status_code=403, detail="Permission denied")

    estimate = db.query(Estimate).filter(Estimate.id == estimate_id).first()
    if not estimate:
        raise HTTPException(status_code=404, detail="Estimate not found")

    if estimate.status == "approved":
        raise HTTPException(status_code=400, detail="Cannot reject approved estimate")

    estimate.status = "rejected"
    db.commit()
    db.refresh(estimate)

    return {"message": "Estimate rejected", "estimate_id": estimate.id}

@app.get("/api/estimate/download/{estimate_id}")
@app.get("/download/{estimate_id}")
async def download_pdf(estimate_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    estimate = db.query(Estimate).filter(Estimate.id == estimate_id).first()

    if not estimate:
        raise HTTPException(status_code=404, detail="Estimate not found.")

    if not estimate.pdf_path:
        raise HTTPException(status_code=404, detail="PDF not generated yet.")

    if not os.path.exists(estimate.pdf_path):
        raise HTTPException(status_code=404, detail="PDF file missing from disk.")

    return FileResponse(
        estimate.pdf_path,
        filename=os.path.basename(estimate.pdf_path),
        media_type="application/pdf"
    )
