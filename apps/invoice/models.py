from sqlalchemy import (Column, Integer, String, Float, Date, DateTime, ForeignKey,
                        Text, Table, CheckConstraint)
from sqlalchemy.orm import relationship, registry, validates
from datetime import datetime, timezone
from server.base import Base


class Advertiser(Base):
    __tablename__ = "advertisers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(Text, nullable=False)
    gstin = Column(String, nullable=False)


class AgencyService(Base):
    __tablename__ = "agency_services"
    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, nullable=False, index=True)  # media, retainer, one_time
    external = Column(Integer, default=1) # internal, external
    ro_type = Column(String, nullable=True)  # internal & external. for external-media, address and gstin - compulsory
    name = Column(String, nullable=False)
    address = Column(Text, nullable=True) # required in publisher form, not required in platform form
    gstin = Column(String, nullable=True) # required in publisher form, not required in platform form
    internal_release_to = Column(String, nullable=True)  # email id of the internal delivery person - for internal ro
    estimate_hidden = Column(Integer, default=1)
    media_hidden_platform_estimate_flag = Column(Integer, default=0)
    estimate_items = relationship("EstimateItem", back_populates="agency_service")


class EstimateItem(Base):
    __tablename__ = "estimate_items"
    id = Column(Integer, primary_key=True, index=True)
    agency_service_id = Column(Integer, ForeignKey("agency_services.id"), nullable=True, index=True)
    agency_service_name = Column(String, nullable=True)
    advertiser_name = Column(String, nullable=True)
    type = Column(String, nullable=True)
    estimate_amount = Column(Float, nullable=True)
    media_agency_fee_percentage = Column(Float, nullable=True)
    media_agency_fee_fixed = Column(Float, nullable=True)
    media_agency_fee = Column(Float, nullable=True)
    media_hidden_platform_estimate_flag = Column(Integer, default=0)
    retainer_remark = Column(String, nullable=True)
    one_time_particular = Column(String, nullable=True)
    released_amount = Column(Float, default=0)
    status = Column(String, default="pending")

    release_orders = relationship("ReleaseOrder", back_populates="estimate_item")
    estimate_id = Column(Integer, ForeignKey("estimates.id"), nullable=False, index=True)
    estimate = relationship("Estimate", back_populates="estimate_items")
    agency_service = relationship("AgencyService", back_populates="estimate_items")

    def to_dict(self):
        return {
            "id": self.id,
            "agency_service_id": self.agency_service_id,
            "estimate_amount": self.estimate_amount,
            "media_agency_fee_percentage": self.media_agency_fee_percentage,
            "media_agency_fee_fixed": self.media_agency_fee_fixed,
            "media_agency_fee": self.media_agency_fee,
            "retainer_remark": self.retainer_remark,
            "one_time_particular": self.one_time_particular,
            "type": self.type,
        }

    def reset_defaults(self):
        self.agency_service_id = None
        self.agency_service_name = None
        self.advertiser_name = None
        self.type = None
        self.estimate_amount = None
        self.media_agency_fee_percentage = None
        self.media_agency_fee_fixed = None
        self.media_agency_fee = None
        self.media_hidden_platform_estimate_flag = 0
        self.retainer_remark = None
        self.one_time_particular = None
        self.released_amount = 0
        self.status = "pending"


class Estimate(Base):
    __tablename__ = "estimates"
    id = Column(Integer, primary_key=True, index=True)
    creation_date = Column(DateTime, default=lambda: datetime.now())
    estimate_number = Column(Integer, unique=True, nullable=True)
    estimate_number_text = Column(String, unique=True, nullable=True)
    gst_rate = Column(Float, default=18)
    gross_total = Column(Float, nullable=False)
    gst_amount = Column(Float, nullable=False)
    net_total = Column(Float, nullable=False)
    approval_date = Column(DateTime, nullable=True)
    agency_fee = Column(Float, nullable=False)
    estimate_amount = Column(Float, nullable=False)
    released_amount = Column(Float, default=0)
    status = Column(String, default="pending")
    is_deleted = Column(Integer, default=0)
    pdf_path = Column(String, nullable=True)
    filename = Column(String, nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    campaign_name = Column(String(255), nullable=False)
    campaign_start_date = Column(DateTime, nullable=False)
    campaign_end_date = Column(DateTime, nullable=False)
    business_estimate_item_type = Column(String(255), nullable=False)

    po_status = Column(String, default="pending")
    po_number = Column(String, nullable=True)
    po_amount = Column(Float, nullable=True)
    po_date = Column(DateTime, nullable=True)
    po_pdf_path = Column(String, nullable=True)
    po_filename = Column(String, nullable=True)

    approved_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    approval_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    po_uploaded_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    advertiser_id = Column(Integer, ForeignKey("advertisers.id"), nullable=False)

    advertiser = relationship("Advertiser", backref="estimates")
    estimate_items = relationship("EstimateItem", back_populates="estimate", cascade="all, delete-orphan")
    release_orders = relationship("ReleaseOrder", back_populates="estimate")

    __table_args__ = (
        CheckConstraint('gst_rate > 0', name='check_gst_rate_positive'),
    )

    @validates('gst_rate')
    def validate_gst_rate(self, key, value):
        if value is not None and value <= 0:
            raise ValueError("GST rate must be greater than zero.")
        return value

    @validates('business_estimate_item_type')
    def validate_business_estimate_item_type(self, key, value):
        if value not in ['media', 'retainer', 'one_time']:
            raise ValueError("Invalid business_estimate_item_type.")
        return value


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"
    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date, nullable=False)
    po_number = Column(Integer, nullable=False)
    pdf_path = Column(String, nullable=False)
    filename = Column(String, nullable=False)


class Publisher(Base):
    __tablename__ = "publishers"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    address = Column(Text, nullable=False)
    gstin = Column(String, nullable=False)


class ReleaseOrderItem(Base):
    __tablename__ = "release_order_items"
    id = Column(Integer, primary_key=True, index=True)
    site_name = Column(String, nullable=True)
    ad_unit = Column(String, nullable=True)
    buying_type = Column(String, nullable=True)
    media_cost = Column(Float, nullable=True)
    media_cost_gst_inc = Column(Float, nullable=True)


class ReleaseOrder(Base):
    __tablename__ = "release_orders"
    id = Column(Integer, primary_key=True, index=True)
    release_order_number = Column(Integer, unique=True, nullable=True, index=True)
    release_order_number_text = Column(String, nullable=True)
    insertion_order_number = Column(Integer, unique=True, nullable=True, index=True)
    insertion_order_number_text = Column(String, nullable=True)
    order_type = Column(String, nullable=False, index=True)
    advertiser_name = Column(String, nullable=True)
    vendor_name = Column(String, nullable=False)
    agency_service_name = Column(String, nullable=False)
    gst_rate = Column(Float, nullable=True)
    insertion_amount_total = Column(Float, nullable=False)
    media_amount_total = Column(Float, nullable=False)
    is_deleted = Column(Integer, default=0)
    ro_pdf_path = Column(String, nullable=True)
    io_pdf_path = Column(String, nullable=True)
    ro_filename = Column(String, nullable=True)
    io_filename = Column(String, nullable=True)

    creation_date = Column(DateTime, default=lambda: datetime.now())
    io_approval_date = Column(DateTime, nullable=True)
    team_approval_date = Column(DateTime, nullable=True)
    finance_approval_date = Column(DateTime, nullable=True)

    io_approval_status = Column(String, default="pending")
    io_auto_approved = Column(Integer, default=0)
    team_approval_status = Column(String, default="pending")
    finance_approval_status = Column(String, default="pending")
    vendor_payment_status = Column(String, default="NA")

    team_approval_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    team_approved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    deliverable_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    io_approval_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    finance_approval_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    payment_status_updated_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    estimate_item_id = Column(Integer, ForeignKey("estimate_items.id"), nullable=False, index=True)
    vendor_id = Column(Integer, ForeignKey("agency_services.id"), nullable=False)
    estimate_id = Column(Integer, ForeignKey("estimates.id"), nullable=False, index=True)

    vendor = relationship("AgencyService", backref="release_orders")
    estimate_item = relationship("EstimateItem", back_populates="release_orders")
    estimate = relationship("Estimate", back_populates="release_orders")

    insertion_items = Column(Text, nullable=True)
    release_items = Column(Text, nullable=True)


    __table_args__ = (
        CheckConstraint('gst_rate > 0', name='check_gst_rate_positive'),
    )

    @validates('gst_rate')
    def validate_gst_rate(self, key, value):
        if value is not None and value <= 0:
            raise ValueError("GST rate must be greater than zero.")
        return value


class ReleaseOrderDepartmentApproval(Base):
    __tablename__ = "release_order_department_approvals"

    id = Column(Integer, primary_key=True)
    release_order_id = Column(Integer, ForeignKey("release_orders.id"), nullable=False)
    estimate_item_id = Column(Integer, ForeignKey("estimate_items.id"), nullable=False)
    estimate_id = Column(Integer, ForeignKey("estimates.id"), nullable=False)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=False)
    approval_status = Column(String, default="pending")
    approved_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)



