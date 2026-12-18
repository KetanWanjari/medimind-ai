"""Patient schemas."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class BloodType(str, Enum):
    A_POS = "A+"
    A_NEG = "A-"
    B_POS = "B+"
    B_NEG = "B-"
    AB_POS = "AB+"
    AB_NEG = "AB-"
    O_POS = "O+"
    O_NEG = "O-"
    UNKNOWN = "unknown"


class PatientProfileResponse(BaseModel):
    id: UUID
    user_id: UUID
    patient_number: str
    blood_type: BloodType
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    bmi: Optional[float] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    insurance_provider: Optional[str] = None
    insurance_policy_number: Optional[str] = None
    insurance_group_number: Optional[str] = None
    primary_care_doctor_id: Optional[UUID] = None
    preferred_pharmacy: Optional[str] = None
    preferred_hospital: Optional[str] = None
    consent_share_data: bool
    consent_research: bool
    consent_marketing: bool
    communication_preferences: Dict[str, Any]
    is_deleted: bool
    deleted_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PatientProfileCreate(BaseModel):
    user_id: UUID
    blood_type: BloodType = BloodType.UNKNOWN
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    insurance_provider: Optional[str] = None
    insurance_policy_number: Optional[str] = None
    insurance_group_number: Optional[str] = None
    primary_care_doctor_id: Optional[UUID] = None
    preferred_pharmacy: Optional[str] = None
    preferred_hospital: Optional[str] = None
    consent_share_data: bool = False
    consent_research: bool = False
    consent_marketing: bool = False


class PatientProfileUpdate(BaseModel):
    blood_type: Optional[BloodType] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    emergency_contact_name: Optional[str] = None
    emergency_contact_relationship: Optional[str] = None
    emergency_contact_phone: Optional[str] = None
    insurance_provider: Optional[str] = None
    insurance_policy_number: Optional[str] = None
    insurance_group_number: Optional[str] = None
    primary_care_doctor_id: Optional[UUID] = None
    preferred_pharmacy: Optional[str] = None
    preferred_hospital: Optional[str] = None
    consent_share_data: Optional[bool] = None
    consent_research: Optional[bool] = None
    consent_marketing: Optional[bool] = None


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
    doctor_id: UUID
    doctor_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class MedicalRecordSummary(BaseModel):
    id: UUID
    record_number: str
    record_type: str
    title: str
    description: Optional[str] = None
    created_at: datetime
    doctor_id: UUID
    doctor_name: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class VitalSignsSummary(BaseModel):
    id: UUID
    recorded_at: datetime
    temperature_celsius: Optional[float] = None
    heart_rate_bpm: Optional[int] = None
    respiratory_rate_bpm: Optional[int] = None
    systolic_bp_mmhg: Optional[int] = None
    diastolic_bp_mmhg: Optional[int] = None
    oxygen_saturation_pct: Optional[float] = None
    weight_kg: Optional[float] = None
    pain_scale: Optional[int] = None

    model_config = ConfigDict(from_attributes=True)


class NotificationSummary(BaseModel):
    id: UUID
    type: str
    priority: str
    title: str
    message: str
    is_read: bool
    created_at: datetime
    action_url: Optional[str] = None
    action_label: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class PatientDashboardStats(BaseModel):
    total_appointments: int
    upcoming_appointments: int
    recent_medical_records: int
    recent_vital_signs: int
    unread_notifications: int


class PatientDashboardResponse(BaseModel):
    stats: PatientDashboardStats
    upcoming_appointments: List[AppointmentSummary]
    recent_medical_records: List[MedicalRecordSummary]
    recent_vital_signs: List[VitalSignsSummary]
    recent_notifications: List[NotificationSummary]
    health_insights: List[Any] = []