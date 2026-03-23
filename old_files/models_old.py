from sqlalchemy import Column, Integer, String, Float, Date, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from database import Base  # Ensure you have a database setup file

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String(20), nullable=False)  
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationship (Optional, if you want back-referencing)
    estimates = relationship("Estimate", back_populates="creator")

class Estimate(Base):
    __tablename__ = "estimates"
    id = Column(Integer, primary_key=True, index=True)
    advertiser_name = Column(String(255), nullable=False)
    campaign_name = Column(String(255), nullable=False)
    brand_name = Column(String(255), nullable=False)
    campaign_start = Column(Date, nullable=False)  
    campaign_end = Column(Date, nullable=False)
    advertiser_address = Column(String, nullable=False)
    gstin = Column(String(15), nullable=False)
    campaign_amount = Column(Float, nullable=False)
    services_cost = Column(Float, nullable=False)
    estimate_number = Column(String(50), unique=True, nullable=True)  
    estimate_date = Column(DateTime, nullable=True)
    status = Column(String, default="pending")
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    pdf_path = Column(String, nullable=True)  

    # Relationship (Optional)
    creator = relationship("User", back_populates="estimates")
