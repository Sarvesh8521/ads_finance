from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Table, Float, Date
from sqlalchemy.orm import relationship, registry
from datetime import datetime, timezone
from server.base import Base

role_permissions = Table(
    "role_permissions",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True)
)

user_agencies = Table(
    "user_agencies",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
    Column("agency_id", Integer, ForeignKey("agencies.id", ondelete="CASCADE"), primary_key=True)
)

department_team_leads = Table(
    "department_team_leads",
    Base.metadata,
    Column(
        "department_team_lead_user_id", Integer, ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True),
    Column("department_id", Integer, ForeignKey("departments.id", ondelete="CASCADE"), primary_key=True)
)


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    is_active = Column(Integer, default=1)  # 1 for active, 0 for inactive
    is_superuser = Column(Integer, default=0)  # 1 for superuser, 0 for normal user
    role_id = Column(Integer, ForeignKey("roles.id"), nullable=True)
    role = relationship("Role", lazy="joined")
    agencies = relationship("Agency", secondary=user_agencies, back_populates="users")
    is_staff = Column(Integer, default=0)
    registered_by = Column(Integer, ForeignKey('users.id'), nullable=True)
    registered_user = relationship("User", remote_side="[User.id]", backref="registered_users")
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True)
    department = relationship("Department", back_populates="members")
    team_lead_departments = relationship("Department", secondary=department_team_leads,
                                         back_populates="team_leads")


class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    permissions = relationship("Permission", secondary=role_permissions, back_populates="roles")
    users = relationship("User", back_populates="role")


class Permission(Base):
    __tablename__ = "permissions"
    id = Column(Integer, primary_key=True, index=True)
    code_name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String(255), nullable=False)
    roles = relationship("Role", secondary=role_permissions, back_populates="permissions")


class Agency(Base):
    __tablename__ = "agencies"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    address_1 = Column(String(255), nullable=True)
    address_2 = Column(String(255), nullable=True)
    address_3 = Column(String(255), nullable=True)
    address_4 = Column(String(255), nullable=True)
    gstin = Column(String(255), nullable=False)
    users = relationship("User", secondary=user_agencies, back_populates="agencies")


class Department(Base):
    __tablename__ = "departments"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True, nullable=False)
    members = relationship("User", back_populates="department")
    team_leads = relationship("User", secondary=department_team_leads, back_populates="team_lead_departments")

