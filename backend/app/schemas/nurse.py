"""Nurse schemas."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class NurseProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    employee_id: str
    license_number: str
    license_state: str
    license_expiry: datetime
    nursing_degree: Optional[str] = None
    graduation_year: Optional[int] = None
    certifications: List[str] = []
    specializations: List[str] = []
    department: Optional[str] = None
    unit: Optional[str] = None
    shift: Optional[str] = None
    years_of_experience: int
    is_active: bool
    on_leave: bool
    leave_reason: Optional[str] = None
    leave_until: Optional[datetime] = None
    is_deleted: bool
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PatientSummary(BaseModel):
    id: UUID
    user_id: UUID
    patient_number: str
    user: Optional[Dict[str, Any]] = None
    blood_type: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class AppointmentSummary(BaseModel):
    id: UUID
    appointment_number: str
    appointment_type: str
    status: str
    scheduled_at: datetime
    duration_minutes: int
    location: Optional[str] = None
    is_telehealth: bool
    patient_id: UUID
    patient_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class NurseDashboardStats(BaseModel):
    assigned_patients: int
    todays_appointments: int
    vitals_due_today: int
    meds_due_this_shift: int


class NurseDashboardResponse(BaseModel):
    stats: NurseDashboardStats
    todays_appointments: List[AppointmentSummary]
    assigned_patients: List[PatientSummary]
    vitals_due: List