"""User schemas."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserRole(str, Enum):
    """User roles."""
    PATIENT = "patient"
    DOCTOR = "doctor"
    NURSE = "nurse"
    ADMIN = "admin"


class UserStatus(str, Enum):
    """User status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"


# Request schemas
class UserCreate(BaseModel):
    """Create user request."""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    date_of_birth: Optional[datetime] = None
    gender: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = Field(None, max_length=500)
    emergency_contact: Optional[str] = Field(None, max_length=255)
    emergency_phone: Optional[str] = Field(None, max_length=20)
    role: UserRole = UserRole.PATIENT
    status: UserStatus = UserStatus.PENDING_VERIFICATION


class UserUpdate(BaseModel):
    """Update user request."""
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=100)
    full_name: Optional[str] = Field(None, min_length=1, max_length=255)
    phone: Optional[str] = Field(None, max_length=20)
    date_of_birth: Optional[datetime] = None
    gender: Optional[str] = Field(None, max_length=20)
    address: Optional[str] = Field(None, max_length=500)
    emergency_contact: Optional[str] = Field(None, max_length=255)
    emergency_phone: Optional[str] = Field(None, max_length=20)
    status: Optional[UserStatus] = None
    role_id: Optional[UUID] = None
    two_factor_enabled: Optional[bool] = None
    preferences: Optional[Dict[str, Any]] = None
    timezone: Optional[str] = Field(None, max_length=50)
    language: Optional[str] = Field(None, max_length=10)


class UserPasswordUpdate(BaseModel):
    """Update user password."""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


class UserFilterParams(BaseModel):
    """User filter parameters."""
    role: Optional[UserRole] = None
    status: Optional[UserStatus] = None
    search: Optional[str] = Field(None, description="Search in email, username, full_name")
    email_verified: Optional[bool] = None
    is_deleted: Optional[bool] = False


# Response schemas
class UserResponse(BaseModel):
    """User response."""
    id: UUID
    email: EmailStr
    username: str
    full_name: str
    phone: Optional[str] = None
    date_of_birth: Optional[datetime] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    emergency_contact: Optional[str] = None
    emergency_phone: Optional[str] = None
    role_id: UUID
    role_name: Optional[str] = None
    status: UserStatus
    email_verified: bool
    phone_verified: bool
    last_login_at: Optional[datetime] = None
    last_login_ip: Optional[str] = None
    failed_login_attempts: int
    locked_until: Optional[datetime] = None
    two_factor_enabled: bool
    preferences: Dict[str, Any]
    timezone: str
    language: str
    is_deleted: bool
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserListResponse(BaseModel):
    """User list response with pagination."""
    items: List[UserResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool


class RoleResponse(BaseModel):
    """Role response."""
    id: UUID
    name: str
    description: Optional[str] = None
    permissions: Dict[str, Any]
    is_system: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class RoleCreate(BaseModel):
    """Create role request."""
    name: str = Field(..., min_length=1, max_length=50)
    description: Optional[str] = Field(None, max_length=255)
    permissions: Dict[str, Any] = {}
    is_system: bool = False


class RoleUpdate(BaseModel):
    """Update role request."""
    description: Optional[str] = Field(None, max_length=255)
    permissions: Optional[Dict[str, Any]] = None


class UserActivityResponse(BaseModel):
    """User activity response."""
    user_id: UUID
    last_login_at: Optional[datetime] = None
    last_login_ip: Optional[str] = None
    failed_login_attempts: int
    locked_until: Optional[datetime] = None
    audit_logs_count: int