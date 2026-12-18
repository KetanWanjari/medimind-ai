"""Doctor schemas."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class Specialization(str, Enum):
    CARDIOLOGY = "cardiology"
    DERMATOLOGY = "dermatology"
    ENDOCRINOLOGY = "endocrinology"
    GASTROENTEROLOGY = "gastroenterology"
    GENERAL_PRACTICE = "general_practice"
    GYNECOLOGY = "gynecology"
    NEUROLOGY = "neurology"
    ONCOLOGY = "oncology"
    ORTHOPEDICS = "orthopedics"
    PEDIATRICS = "pediatrics"
    PSYCHIATRY = "psychiatry"
    RADIOLOGY = "radiology"
    UROLOGY = "urology"
    INTERNAL_MEDICINE = "internal_medicine"
    EMERGENCY_MEDICINE = "emergency_medicine"
    FAMILY_MEDICINE = "family_medicine"
    GERIATRICS = "geriatrics"
    NEPHROLOGY = "nephrology"
    PULMONOLOGY = "pulmonology"
    RHEUMATOLOGY = "rheumatology"


class DoctorProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    employee_id: str
    license_number: str
    license_state: str
    license_expiry: datetime
    dea_number: Optional[str] = None
    npi_number: Optional[str] = None
    primary_specialization: Specialization
    secondary_specializations: List[Specialization] = []
    sub_specializations: List[str] = []
    years_of_experience: int
    medical_school: Optional[str] = None
    graduation_year: Optional[int] = None
    residency_program: Optional[str] = None
    fellowship_program: Optional[str] = None
    board_certifications: List[str] = []
    department: Optional[str] = None
    office_location: Optional[str] = None
    office_phone: Optional[str] = None
    accepts_new_patients: bool
    telehealth_available: bool
    availability_schedule: Dict[str, Any]
    appointment_duration_minutes: int
    is_active: bool
    on_leave: bool
    leave_reason: Optional[str] = None
    leave_until: Optional[datetime] = None
    is_deleted: bool
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DoctorProfileCreate(BaseModel):
    user_id: UUID
    employee_id: str
    license_number: str
    license_state: str
    license_expiry: datetime
    dea_number: Optional[str] = None
    npi_number: Optional[str] = None
    primary_specialization: Specialization
    secondary_specializations: List[Specialization] = []
    sub_specializations: List[str] = []
    years_of_experience: int = 0
    medical_school: Optional[str] = None
    graduation_year: Optional[int] = None
    residency_program: Optional[str] = None
    fellowship_program: Optional[str] = None
    board_certifications: List[str] = []
    department: Optional[str] = None
    office_location: Optional[str] = None
    office_phone: Optional[str] = None
    accepts_new_patients: bool = True
    telehealth_available: bool = False
    availability_schedule: Dict[str, Any] = {}
    appointment_duration_minutes: int = 30


class DoctorProfileUpdate(BaseModel):
    license_number: Optional[str] = None
    license_state: Optional[str] = None
    license_expiry: Optional[datetime] = None
    dea_number: Optional[str] = None
    npi_number: Optional[str] = None
    primary_specialization: Optional[Specialization] = None
    secondary_specializations: Optional[List[Specialization]] = None
    sub_specializations: Optional[List[str]] = None
    years_of_experience: Optional[int] = None
    medical_school: Optional[str] = None
    graduation_year: Optional[int] = None
    residency_program: Optional[str] = None
    fellowship_program: Optional[str] = None
    board_certifications: Optional[List[str]] = None
    department: Optional[str] = None
    office_location: Optional[str] = None
    office_phone: Optional[str] = None
    accepts_new_patients: Optional[bool] = None
    telehealth_available: Optional[bool] = None
    availability_schedule: Optional[Dict[str, Any]] = None
    appointment_duration_minutes: Optional[int] = None
    is_active: Optional[bool] = None
    on_leave: Optional[bool] = None
    leave_reason: Optional[str] = None
    leave_until: Optional[datetime] = None


class PatientSummary(BaseModel):
    id: UUID
    user_id: UUID
    patient_number: str
    user: Optional[Dict[str, Any]] = None
    blood_type: Optional[str] = None
    primary_care_doctor_id: Optional[UUID] = None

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
    chief_complaint: Optional[str] = None
    patient_id: UUID
    patient_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class DoctorDashboardStats(BaseModel):
    total_patients: int
    todays_appointments: int
    pending_records: int
    prescriptions_this_week: int


class DoctorDashboardResponse(BaseModel):
    stats: DoctorDashboardStats
    todays_appointments: List[AppointmentSummary]
    recent_patients: List[PatientSummary]
    upcoming_appointments: List[AppointmentSummary]