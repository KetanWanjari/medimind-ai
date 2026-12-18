"""Appointment schemas."""
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class AppointmentStatus(str, Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class AppointmentType(str, Enum):
    CONSULTATION = "consultation"
    FOLLOW_UP = "follow_up"
    ROUTINE_CHECKUP = "routine_checkup"
    EMERGENCY = "emergency"
    TELEHEALTH = "telehealth"
    PROCEDURE = "procedure"
    LAB_WORK = "lab_work"
    IMAGING = "imaging"
    VACCINATION = "vaccination"
    PRE_OPERATIVE = "pre_operative"
    POST_OPERATIVE = "post_operative"


class AppointmentResponse(BaseModel):
    id: UUID
    appointment_number: str
    patient_id: UUID
    doctor_id: UUID
    nurse_id: Optional[UUID] = None
    appointment_type: AppointmentType
    status: AppointmentStatus
    scheduled_at: datetime
    duration_minutes: int
    check_in_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    cancelled_at: Optional[datetime] = None
    cancelled_by: Optional[UUID] = None
    cancellation_reason: Optional[str] = None
    location: Optional[str] = None
    room_number: Optional[str] = None
    is_telehealth: bool
    telehealth_link: Optional[str] = None
    chief_complaint: Optional[str] = None
    reason_for_visit: Optional[str] = None
    notes: Optional[str] = None
    follow_up_required: bool
    follow_up_notes: Optional[str] = None
    follow_up_within_days: Optional[int] = None
    is_deleted: bool
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    # Relations
    patient: Optional[dict] = None
    doctor: Optional[dict] = None
    nurse: Optional[dict] = None

    model_config = ConfigDict(from_attributes=True)


class AppointmentCreate(BaseModel):
    patient_id: UUID
    doctor_id: UUID
    nurse_id: Optional[UUID] = None
    appointment_type: AppointmentType = AppointmentType.CONSULTATION
    scheduled_at: datetime
    duration_minutes: int = 30
    location: Optional[str] = None
    room_number: Optional[str] = None
    is_telehealth: bool = False
    telehealth_link: Optional[str] = None
    chief_complaint: Optional[str] = None
    reason_for_visit: Optional[str] = None
    notes: Optional[str] = None
    follow_up_required: bool = False
    follow_up_notes: Optional[str] = None
    follow_up_within_days: Optional[int] = None


class AppointmentUpdate(BaseModel):
    appointment_type: Optional[AppointmentType] = None
    scheduled_at: Optional[datetime] = None
    duration_minutes: Optional[int] = None
    location: Optional[str] = None
    room_number: Optional[str] = None
    is_telehealth: Optional[bool] = None
    telehealth_link: Optional[str] = None
    chief_complaint: Optional[str] = None
    reason_for_visit: Optional[str] = None
    notes: Optional[str] = None
    follow_up_required: Optional[bool] = None
    follow_up_notes: Optional[str] = None
    follow_up_within_days: Optional[int] = None


class AppointmentStatusUpdate(BaseModel):
    status: AppointmentStatus
    reason: Optional[str] = None


class AppointmentListResponse(BaseModel):
    items: List[AppointmentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    has_next: bool
    has_prev: bool