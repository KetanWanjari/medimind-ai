"""Clinical models: appointments, medical records, diagnoses, prescriptions, vital signs, etc."""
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
    Float,
    CheckConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel, BaseModelWithSoftDelete


class AppointmentStatus(str, enum.Enum):
    """Appointment status enumeration."""
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CHECKED_IN = "checked_in"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"
    RESCHEDULED = "rescheduled"


class AppointmentType(str, enum.Enum):
    """Appointment type enumeration."""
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


class Appointment(BaseModelWithSoftDelete):
    """Appointment model."""

    __tablename__ = "appointments"

    appointment_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    doctor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("doctor_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    nurse_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("nurse_profiles.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Scheduling
    appointment_type: Mapped[AppointmentType] = mapped_column(
        Enum(AppointmentType), default=AppointmentType.CONSULTATION, nullable=False
    )
    status: Mapped[AppointmentStatus] = mapped_column(
        Enum(AppointmentStatus), default=AppointmentStatus.SCHEDULED, nullable=False, index=True
    )
    scheduled_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, index=True
    )
    duration_minutes: Mapped[int] = mapped_column(Integer, default=30, nullable=False)
    check_in_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    cancelled_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    cancellation_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Location and details
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    room_number: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_telehealth: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    telehealth_link: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Clinical
    chief_complaint: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    reason_for_visit: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Follow-up
    follow_up_required: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    follow_up_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    follow_up_within_days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Relationships
    patient: Mapped["PatientProfile"] = relationship(
        "PatientProfile", back_populates="appointments", foreign_keys=[patient_id]
    )
    doctor: Mapped["DoctorProfile"] = relationship(
        "DoctorProfile", back_populates="appointments", foreign_keys=[doctor_id]
    )
    nurse: Mapped[Optional["NurseProfile"]] = relationship(
        "NurseProfile", foreign_keys=[nurse_id]
    )
    medical_record: Mapped[Optional["MedicalRecord"]] = relationship(
        "MedicalRecord", back_populates="appointment", uselist=False
    )

    __table_args__ = (
        Index("ix_appointments_patient_scheduled", "patient_id", "scheduled_at"),
        Index("ix_appointments_doctor_scheduled", "doctor_id", "scheduled_at"),
        Index("ix_appointments_status_scheduled", "status", "scheduled_at"),
        # Prevent double-booking
        UniqueConstraint(
            "doctor_id",
            "scheduled_at",
            "duration_minutes",
            name="uq_doctor_time_slot"
        ),
    )


class MedicalRecord(BaseModelWithSoftDelete):
    """Medical record model."""

    __tablename__ = "medical_records"

    record_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    doctor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("doctor_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    appointment_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("appointments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Record details
    record_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Clinical data
    symptoms: Mapped[Optional[List[str]]] = mapped_column(ARRAY(Text), default=list, nullable=False)
    findings: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assessment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    plan: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # ICD-10 codes
    icd10_codes: Mapped[List[str]] = mapped_column(ARRAY(String(20)), default=list, nullable=False)

    # Status
    is_confidential: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    patient: Mapped["PatientProfile"] = relationship(
        "PatientProfile", back_populates="medical_records"
    )
    doctor: Mapped["DoctorProfile"] = relationship(
        "DoctorProfile", back_populates="medical_records"
    )
    appointment: Mapped[Optional["Appointment"]] = relationship(
        "Appointment", back_populates="medical_record"
    )
    diagnoses: Mapped[List["Diagnosis"]] = relationship(
        "Diagnosis", back_populates="medical_record", cascade="all, delete-orphan"
    )
    prescriptions: Mapped[List["Prescription"]] = relationship(
        "Prescription", back_populates="medical_record", cascade="all, delete-orphan"
    )
    clinical_notes: Mapped[List["ClinicalNote"]] = relationship(
        "ClinicalNote", back_populates="medical_record", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_medical_records_patient_date", "patient_id", "created_at"),
        Index("ix_medical_records_doctor_date", "doctor_id", "created_at"),
    )


class DiagnosisStatus(str, enum.Enum):
    """Diagnosis status."""
    PROVISIONAL = "provisional"
    CONFIRMED = "confirmed"
    RULED_OUT = "ruled_out"
    CHRONIC = "chronic"
    RESOLVED = "resolved"


class Diagnosis(BaseModelWithSoftDelete):
    """Diagnosis model."""

    __tablename__ = "diagnoses"

    medical_record_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("medical_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    doctor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("doctor_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Diagnosis details
    icd10_code: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    icd10_description: Mapped[str] = mapped_column(String(500), nullable=False)
    diagnosis_name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[DiagnosisStatus] = mapped_column(
        Enum(DiagnosisStatus), default=DiagnosisStatus.PROVISIONAL, nullable=False
    )

    # Clinical details
    onset_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    severity: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    medical_record: Mapped["MedicalRecord"] = relationship(
        "MedicalRecord", back_populates="diagnoses"
    )
    patient: Mapped["PatientProfile"] = relationship("PatientProfile")
    doctor: Mapped["DoctorProfile"] = relationship("DoctorProfile")

    __table_args__ = (
        Index("ix_diagnoses_patient_status", "patient_id", "status"),
        Index("ix_diagnoses_icd10", "icd10_code"),
    )


class PrescriptionStatus(str, enum.Enum):
    """Prescription status."""
    ACTIVE = "active"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    EXPIRED = "expired"
    ON_HOLD = "on_hold"


class Prescription(BaseModelWithSoftDelete):
    """Prescription model."""

    __tablename__ = "prescriptions"

    prescription_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    medical_record_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("medical_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    doctor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("doctor_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Medication details
    medication_name: Mapped[str] = mapped_column(String(255), nullable=False)
    generic_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    strength: Mapped[str] = mapped_column(String(100), nullable=False)
    dosage_form: Mapped[str] = mapped_column(String(100), nullable=False)
    route: Mapped[str] = mapped_column(String(100), nullable=False)
    frequency: Mapped[str] = mapped_column(String(100), nullable=False)
    duration_days: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    refills_allowed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    refills_remaining: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Instructions
    instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    special_instructions: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Dates
    prescribed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    start_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    end_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Status
    status: Mapped[PrescriptionStatus] = mapped_column(
        Enum(PrescriptionStatus), default=PrescriptionStatus.ACTIVE, nullable=False
    )
    is_controlled_substance: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    dea_schedule: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)

    # Pharmacy
    pharmacy_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    pharmacy_phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)

    # Relationships
    medical_record: Mapped["MedicalRecord"] = relationship(
        "MedicalRecord", back_populates="prescriptions"
    )
    patient: Mapped["PatientProfile"] = relationship("PatientProfile")
    doctor: Mapped["DoctorProfile"] = relationship("DoctorProfile", back_populates="prescriptions")
    medication_administrations: Mapped[List["MedicationAdministration"]] = relationship(
        "MedicationAdministration", back_populates="prescription", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_prescriptions_patient_status", "patient_id", "status"),
        Index("ix_prescriptions_doctor_date", "doctor_id", "prescribed_at"),
    )


class Medication(BaseModelWithSoftDelete):
    """Patient medication list (current medications)."""

    __tablename__ = "medications"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    prescription_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("prescriptions.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Medication details
    medication_name: Mapped[str] = mapped_column(String(255), nullable=False)
    generic_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    strength: Mapped[str] = mapped_column(String(100), nullable=False)
    dosage_form: Mapped[str] = mapped_column(String(100), nullable=False)
    route: Mapped[str] = mapped_column(String(100), nullable=False)
    frequency: Mapped[str] = mapped_column(String(100), nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    stopped_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    stop_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Prescribing info
    prescribed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    prescribing_doctor_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("doctor_profiles.id", ondelete="SET NULL"), nullable=True
    )

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    patient: Mapped["PatientProfile"] = relationship("PatientProfile", back_populates="medications")
    prescription: Mapped[Optional["Prescription"]] = relationship("Prescription")

    __table_args__ = (
        Index("ix_medications_patient_active", "patient_id", "is_active"),
    )


class AllergySeverity(str, enum.Enum):
    """Allergy severity."""
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    LIFE_THREATENING = "life_threatening"
    UNKNOWN = "unknown"


class AllergyType(str, enum.Enum):
    """Allergy type."""
    DRUG = "drug"
    FOOD = "food"
    ENVIRONMENTAL = "environmental"
    LATEX = "latex"
    OTHER = "other"


class Allergy(BaseModelWithSoftDelete):
    """Allergy model."""

    __tablename__ = "allergies"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Allergen details
    allergen: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    allergen_type: Mapped[AllergyType] = mapped_column(
        Enum(AllergyType), default=AllergyType.OTHER, nullable=False
    )
    severity: Mapped[AllergySeverity] = mapped_column(
        Enum(AllergySeverity), default=AllergySeverity.UNKNOWN, nullable=False
    )

    # Reaction details
    reaction: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    symptoms: Mapped[List[str]] = mapped_column(ARRAY(Text), default=list, nullable=False)

    # Dates
    onset_date: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    diagnosed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    patient: Mapped["PatientProfile"] = relationship("PatientProfile", back_populates="allergies")

    __table_args__ = (
        Index("ix_allergies_patient_active", "patient_id", "is_active"),
        UniqueConstraint("patient_id", "allergen", name="uq_patient_allergen"),
    )


class VitalSigns(BaseModel):
    """Vital signs model."""

    __tablename__ = "vital_signs"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    recorded_by_nurse_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("nurse_profiles.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    appointment_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("appointments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Vital signs
    temperature_celsius: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    heart_rate_bpm: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    respiratory_rate_bpm: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    systolic_bp_mmhg: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    diastolic_bp_mmhg: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    oxygen_saturation_pct: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    weight_kg: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    height_cm: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    bmi: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    pain_scale: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # 0-10
    glasgow_coma_scale: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # 3-15

    # Context
    position: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # sitting, standing, lying
    site: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # oral, axillary, rectal, etc.
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Recorded at
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False, index=True
    )

    # Relationships
    patient: Mapped["PatientProfile"] = relationship("PatientProfile", back_populates="vital_signs")
    recorded_by_nurse: Mapped[Optional["NurseProfile"]] = relationship(
        "NurseProfile", back_populates="vital_signs_entries"
    )
    appointment: Mapped[Optional["Appointment"]] = relationship("Appointment")

    __table_args__ = (
        Index("ix_vital_signs_patient_recorded", "patient_id", "recorded_at"),
        CheckConstraint("temperature_celsius >= 30 AND temperature_celsius <= 45", name="ck_temperature_range"),
        CheckConstraint("heart_rate_bpm >= 20 AND heart_rate_bpm <= 250", name="ck_heart_rate_range"),
        CheckConstraint("systolic_bp_mmhg >= 50 AND systolic_bp_mmhg <= 300", name="ck_systolic_bp_range"),
        CheckConstraint("diastolic_bp_mmhg >= 20 AND diastolic_bp_mmhg <= 200", name="ck_diastolic_bp_range"),
        CheckConstraint("oxygen_saturation_pct >= 50 AND oxygen_saturation_pct <= 100", name="ck_o2_sat_range"),
        CheckConstraint("pain_scale >= 0 AND pain_scale <= 10", name="ck_pain_scale_range"),
        CheckConstraint("glasgow_coma_scale >= 3 AND glasgow_coma_scale <= 15", name="ck_gcs_range"),
    )


class NursingAssessment(BaseModelWithSoftDelete):
    """Nursing assessment model."""

    __tablename__ = "nursing_assessments"

    assessment_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    nurse_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("nurse_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    appointment_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("appointments.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Assessment type
    assessment_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)

    # Assessment data (structured)
    subjective: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    objective: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assessment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    plan: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Risk assessments
    fall_risk_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    pressure_ulcer_risk_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    nutritional_risk_score: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Status
    status: Mapped[str] = mapped_column(String(50), default="draft", nullable=False)

    # Relationships
    patient: Mapped["PatientProfile"] = relationship("PatientProfile")
    nurse: Mapped["NurseProfile"] = relationship("NurseProfile", back_populates="nursing_assessments")
    appointment: Mapped[Optional["Appointment"]] = relationship("Appointment")

    __table_args__ = (
        Index("ix_nursing_assessments_patient_date", "patient_id", "created_at"),
        Index("ix_nursing_assessments_nurse_date", "nurse_id", "created_at"),
    )


class ClinicalNote(BaseModelWithSoftDelete):
    """Clinical note model."""

    __tablename__ = "clinical_notes"

    note_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    medical_record_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("medical_records.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    doctor_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("doctor_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Note details
    note_type: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # Structured fields
    subjective: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    objective: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    assessment: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    plan: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Status
    is_confidential: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    signed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    signed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    # Relationships
    medical_record: Mapped["MedicalRecord"] = relationship(
        "MedicalRecord", back_populates="clinical_notes"
    )
    patient: Mapped["PatientProfile"] = relationship("PatientProfile")
    doctor: Mapped["DoctorProfile"] = relationship("DoctorProfile", back_populates="clinical_notes")

    __table_args__ = (
        Index("ix_clinical_notes_patient_date", "patient_id", "created_at"),
        Index("ix_clinical_notes_doctor_date", "doctor_id", "created_at"),
    )


class MedicationAdministration(BaseModel):
    """Medication administration record."""

    __tablename__ = "medication_administrations"

    administration_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    prescription_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("prescriptions.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    administered_by_nurse_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("nurse_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Medication details (denormalized for audit trail)
    medication_name: Mapped[str] = mapped_column(String(255), nullable=False)
    strength: Mapped[str] = mapped_column(String(100), nullable=False)
    dosage_form: Mapped[str] = mapped_column(String(100), nullable=False)
    route: Mapped[str] = mapped_column(String(100), nullable=False)
    dose_given: Mapped[str] = mapped_column(String(100), nullable=False)

    # Administration details
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    administered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(
        String(50), default="scheduled", nullable=False
    )  # scheduled, administered, missed, refused, held

    # Site and method
    site: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    method: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Verification
    verified_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    refusal_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    hold_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    prescription: Mapped[Optional["Prescription"]] = relationship(
        "Prescription", back_populates="medication_administrations"
    )
    patient: Mapped["PatientProfile"] = relationship("PatientProfile")
    administered_by_nurse: Mapped["NurseProfile"] = relationship(
        "NurseProfile", back_populates="medication_administrations"
    )

    __table_args__ = (
        Index("ix_med_admin_patient_scheduled", "patient_id", "scheduled_at"),
        Index("ix_med_admin_nurse_scheduled", "administered_by_nurse_id", "scheduled_at"),
        Index("ix_med_admin_status_scheduled", "status", "scheduled_at"),
    )