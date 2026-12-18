"""Patient, Doctor, and Nurse profile models."""
import enum
import uuid
from datetime import datetime, timezone
from typing import Optional, List

from sqlalchemy import (
    String,
    Text,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    UniqueConstraint,
    Boolean,
    Integer,
    func,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel, BaseModelWithSoftDelete


class BloodType(str, enum.Enum):
    """Blood type enumeration."""
    A_POS = "A+"
    A_NEG = "A-"
    B_POS = "B+"
    B_NEG = "B-"
    AB_POS = "AB+"
    AB_NEG = "AB-"
    O_POS = "O+"
    O_NEG = "O-"
    UNKNOWN = "unknown"


class PatientProfile(BaseModelWithSoftDelete):
    """Patient profile model."""

    __tablename__ = "patient_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    patient_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    blood_type: Mapped[BloodType] = mapped_column(
        Enum(BloodType), default=BloodType.UNKNOWN, nullable=False
    )
    height_cm: Mapped[Optional[float]] = mapped_column(nullable=True)
    weight_kg: Mapped[Optional[float]] = mapped_column(nullable=True)
    bmi: Mapped[Optional[float]] = mapped_column(nullable=True)

    # Emergency contact
    emergency_contact_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    emergency_contact_relationship: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    emergency_contact_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Insurance
    insurance_provider: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    insurance_policy_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    insurance_group_number: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Medical info
    primary_care_doctor_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("doctor_profiles.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    preferred_pharmacy: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    preferred_hospital: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    # Consent and preferences
    consent_share_data: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_research: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    consent_marketing: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    communication_preferences: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="patient_profile")
    primary_care_doctor: Mapped[Optional["DoctorProfile"]] = relationship(
        "DoctorProfile", foreign_keys=[primary_care_doctor_id], back_populates="patients"
    )
    assigned_nurses: Mapped[List["NurseProfile"]] = relationship(
        "NurseProfile", secondary="nurse_patient_assignments", back_populates="assigned_patients"
    )
    allergies: Mapped[List["Allergy"]] = relationship(
        "Allergy", back_populates="patient", cascade="all, delete-orphan"
    )
    medications: Mapped[List["Medication"]] = relationship(
        "Medication", back_populates="patient", cascade="all, delete-orphan"
    )
    vital_signs: Mapped[List["VitalSigns"]] = relationship(
        "VitalSigns", back_populates="patient", cascade="all, delete-orphan"
    )
    appointments: Mapped[List["Appointment"]] = relationship(
        "Appointment", back_populates="patient", foreign_keys="Appointment.patient_id"
    )
    medical_records: Mapped[List["MedicalRecord"]] = relationship(
        "MedicalRecord", back_populates="patient", cascade="all, delete-orphan"
    )
    uploaded_documents: Mapped[List["UploadedDocument"]] = relationship(
        "UploadedDocument", back_populates="patient", cascade="all, delete-orphan"
    )
    ai_assessments: Mapped[List["AIAssessment"]] = relationship(
        "AIAssessment", back_populates="patient", cascade="all, delete-orphan"
    )
    notifications: Mapped[List["Notification"]] = relationship(
        "Notification", back_populates="patient", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_patient_profiles_user_active", "user_id", "is_deleted"),
    )


class Specialization(str, enum.Enum):
    """Medical specializations."""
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


class DoctorProfile(BaseModelWithSoftDelete):
    """Doctor profile model."""

    __tablename__ = "doctor_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    employee_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    license_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    license_state: Mapped[str] = mapped_column(String(100), nullable=False)
    license_expiry: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    dea_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True, index=True)
    npi_number: Mapped[Optional[str]] = mapped_column(String(20), nullable=True, index=True)

    # Specialization
    primary_specialization: Mapped[Specialization] = mapped_column(
        Enum(Specialization), nullable=False, index=True
    )
    secondary_specializations: Mapped[List[Specialization]] = mapped_column(
        ARRAY(Enum(Specialization)), default=list, nullable=False
    )
    sub_specializations: Mapped[List[str]] = mapped_column(
        ARRAY(String(100)), default=list, nullable=False
    )

    # Professional info
    years_of_experience: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    medical_school: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    graduation_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    residency_program: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    fellowship_program: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    board_certifications: Mapped[List[str]] = mapped_column(
        ARRAY(String(255)), default=list, nullable=False
    )

    # Practice info
    department: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    office_location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    office_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    accepts_new_patients: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    telehealth_available: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Availability
    availability_schedule: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    appointment_duration_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    on_leave: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    leave_reason: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    leave_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="doctor_profile")
    appointments: Mapped[List["Appointment"]] = relationship(
        "Appointment", back_populates="doctor", foreign_keys="Appointment.doctor_id"
    )
    medical_records: Mapped[List["MedicalRecord"]] = relationship(
        "MedicalRecord", back_populates="doctor"
    )
    prescriptions: Mapped[List["Prescription"]] = relationship(
        "Prescription", back_populates="doctor"
    )
    clinical_notes: Mapped[List["ClinicalNote"]] = relationship(
        "ClinicalNote", back_populates="doctor"
    )
    patients: Mapped[List["PatientProfile"]] = relationship(
        "PatientProfile", foreign_keys="PatientProfile.primary_care_doctor_id", back_populates="primary_care_doctor"
    )

    __table_args__ = (
        Index("ix_doctor_profiles_specialization_active", "primary_specialization", "is_active"),
        Index("ix_doctor_profiles_license_expiry", "license_expiry"),
    )


class NurseProfile(BaseModelWithSoftDelete):
    """Nurse profile model."""

    __tablename__ = "nurse_profiles"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    employee_id: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    license_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    license_state: Mapped[str] = mapped_column(String(100), nullable=False)
    license_expiry: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    # Qualifications
    nursing_degree: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    graduation_year: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    certifications: Mapped[List[str]] = mapped_column(
        ARRAY(String(255)), default=list, nullable=False
    )
    specializations: Mapped[List[str]] = mapped_column(
        ARRAY(String(100)), default=list, nullable=False
    )

    # Work info
    department: Mapped[Optional[str]] = mapped_column(String(100), nullable=True, index=True)
    unit: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    shift: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    years_of_experience: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    on_leave: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    leave_reason: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    leave_until: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="nurse_profile")
    assigned_patients: Mapped[List["PatientProfile"]] = relationship(
        "PatientProfile", secondary="nurse_patient_assignments", back_populates="assigned_nurses"
    )
    vital_signs_entries: Mapped[List["VitalSigns"]] = relationship(
        "VitalSigns", back_populates="recorded_by_nurse"
    )
    nursing_assessments: Mapped[List["NursingAssessment"]] = relationship(
        "NursingAssessment", back_populates="nurse"
    )
    medication_administrations: Mapped[List["MedicationAdministration"]] = relationship(
        "MedicationAdministration", back_populates="administered_by_nurse"
    )

    __table_args__ = (
        Index("ix_nurse_profiles_dept_active", "department", "is_active"),
        Index("ix_nurse_profiles_license_expiry", "license_expiry"),
    )


# Association table for nurse-patient assignments
class NursePatientAssignment(BaseModel):
    """Association table for nurse-patient assignments."""

    __tablename__ = "nurse_patient_assignments"

    nurse_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("nurse_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    assigned_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    assigned_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    __table_args__ = (
        UniqueConstraint("nurse_id", "patient_id", name="uq_nurse_patient_assignment"),
        Index("ix_nurse_patient_active", "nurse_id", "patient_id"),
    )


# Add the assigned_nurses relationship to PatientProfile
# This is handled by the secondary relationship above