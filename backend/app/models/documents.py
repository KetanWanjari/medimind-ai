"""Document and AI models."""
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
    func,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB, ARRAY
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel, BaseModelWithSoftDelete


class DocumentType(str, enum.Enum):
    """Document type enumeration."""
    LAB_RESULT = "lab_result"
    IMAGING_REPORT = "imaging_report"
    DISCHARGE_SUMMARY = "discharge_summary"
    REFERRAL_LETTER = "referral_letter"
    INSURANCE_CARD = "insurance_card"
    CONSENT_FORM = "consent_form"
    ADVANCE_DIRECTIVE = "advance_directive"
    VACCINATION_RECORD = "vaccination_record"
    PRESCRIPTION = "prescription"
    MEDICAL_CERTIFICATE = "medical_certificate"
    OTHER = "other"


class DocumentStatus(str, enum.Enum):
    """Document processing status."""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"
    ARCHIVED = "archived"


class UploadedDocument(BaseModelWithSoftDelete):
    """Uploaded document model."""

    __tablename__ = "uploaded_documents"

    document_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    uploaded_by_user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # File info
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_filename: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size_bytes: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_extension: Mapped[str] = mapped_column(String(20), nullable=False)
    file_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)  # SHA-256

    # Document classification
    document_type: Mapped[DocumentType] = mapped_column(
        Enum(DocumentType), default=DocumentType.OTHER, nullable=False, index=True
    )
    document_category: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Processing
    status: Mapped[DocumentStatus] = mapped_column(
        Enum(DocumentStatus), default=DocumentStatus.UPLOADED, nullable=False, index=True
    )
    processing_started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    processing_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    processing_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Extracted content
    extracted_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    extracted_metadata: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    ai_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    ai_key_findings: Mapped[List[str]] = mapped_column(ARRAY(Text), default=list, nullable=False)

    # Verification
    requires_verification: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    verified_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    verified_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Access control
    is_confidential: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    access_level: Mapped[str] = mapped_column(String(50), default="patient_care_team", nullable=False)

    # Relationships
    patient: Mapped["PatientProfile"] = relationship(
        "PatientProfile", back_populates="uploaded_documents"
    )
    uploaded_by: Mapped["User"] = relationship(
        "User", foreign_keys=[uploaded_by_user_id]
    )

    __table_args__ = (
        Index("ix_uploaded_documents_patient_type", "patient_id", "document_type"),
        Index("ix_uploaded_documents_status", "status", "created_at"),
        Index("ix_uploaded_documents_hash", "file_hash"),
    )


class NotificationType(str, enum.Enum):
    """Notification type."""
    APPOINTMENT_REMINDER = "appointment_reminder"
    APPOINTMENT_CONFIRMED = "appointment_confirmed"
    APPOINTMENT_CANCELLED = "appointment_cancelled"
    APPOINTMENT_RESCHEDULED = "appointment_rescheduled"
    LAB_RESULT_READY = "lab_result_ready"
    PRESCRIPTION_READY = "prescription_ready"
    PRESCRIPTION_REFILL = "prescription_refill"
    MESSAGE_RECEIVED = "message_received"
    DOCUMENT_UPLOADED = "document_uploaded"
    DOCUMENT_VERIFIED = "document_verified"
    VITAL_SIGNS_ALERT = "vital_signs_alert"
    FOLLOW_UP_REQUIRED = "follow_up_required"
    AI_ASSESSMENT_READY = "ai_assessment_ready"
    SYSTEM_ALERT = "system_alert"
    ACCOUNT_UPDATE = "account_update"
    PASSWORD_CHANGED = "password_changed"
    LOGIN_ALERT = "login_alert"


class NotificationPriority(str, enum.Enum):
    """Notification priority."""
    LOW = "low"
    NORMAL = "normal"
    HIGH = "high"
    URGENT = "urgent"


class Notification(BaseModel):
    """Notification model."""

    __tablename__ = "notifications"

    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    # Notification content
    type: Mapped[NotificationType] = mapped_column(
        Enum(NotificationType), nullable=False, index=True
    )
    priority: Mapped[NotificationPriority] = mapped_column(
        Enum(NotificationPriority), default=NotificationPriority.NORMAL, nullable=False
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)

    # Related entities
    related_entity_type: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    related_entity_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), nullable=True, index=True
    )

    # Delivery
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    delivered_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    delivery_method: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # in_app, email, sms, push

    # Actions
    action_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    action_label: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # Expiry
    expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    patient: Mapped["PatientProfile"] = relationship(
        "PatientProfile", back_populates="notifications"
    )

    __table_args__ = (
        Index("ix_notifications_patient_read", "patient_id", "is_read", "created_at"),
        Index("ix_notifications_patient_type", "patient_id", "type"),
        Index("ix_notifications_expires", "expires_at"),
    )


class AIAssessmentType(str, enum.Enum):
    """AI assessment type."""
    HEALTH_RISK = "health_risk"
    TREND_ANALYSIS = "trend_analysis"
    DOCUMENT_SUMMARY = "document_summary"
    MEDICATION_REVIEW = "medication_review"


class AIAssessmentStatus(str, enum.Enum):
    """AI assessment status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REVIEW_REQUIRED = "review_required"


class AIAssessment(BaseModel):
    """AI assessment model."""

    __tablename__ = "ai_assessments"

    assessment_number: Mapped[str] = mapped_column(
        String(50), unique=True, nullable=False, index=True
    )
    patient_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("patient_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    requested_by_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    # Assessment details
    assessment_type: Mapped[AIAssessmentType] = mapped_column(
        Enum(AIAssessmentType), nullable=False, index=True
    )
    status: Mapped[AIAssessmentStatus] = mapped_column(
        Enum(AIAssessmentStatus), default=AIAssessmentStatus.PENDING, nullable=False, index=True
    )

    # Input data
    input_data: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    input_data_hash: Mapped[str] = mapped_column(String(64), nullable=False)

    # Model info
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    model_version: Mapped[str] = mapped_column(String(50), nullable=False)

    # Results
    result: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    risk_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    risk_category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    confidence_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    explanation: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    feature_contributions: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)

    # Processing
    processing_started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    processing_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    processing_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Clinical review
    requires_clinical_review: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    reviewed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reviewed_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    reviewed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    clinical_notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    clinician_agreement: Mapped[Optional[bool]] = mapped_column(Boolean, nullable=True)

    # Warning
    disclaimer_shown: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    patient: Mapped["PatientProfile"] = relationship(
        "PatientProfile", back_populates="ai_assessments"
    )
    requested_by: Mapped[Optional["User"]] = relationship(
        "User", foreign_keys=[requested_by_user_id]
    )

    __table_args__ = (
        Index("ix_ai_assessments_patient_type", "patient_id", "assessment_type"),
        Index("ix_ai_assessments_status", "status", "created_at"),
        Index("ix_ai_assessments_model", "model_name", "model_version"),
    )


class ModelVersion(BaseModel):
    """Model version tracking."""

    __tablename__ = "model_versions"

    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    model_type: Mapped[str] = mapped_column(String(100), nullable=False)
    framework: Mapped[str] = mapped_column(String(50), nullable=False)

    # Model artifacts
    model_path: Mapped[str] = mapped_column(String(500), nullable=False)
    config_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    preprocessing_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    # Performance metrics
    training_dataset: Mapped[str] = mapped_column(String(255), nullable=False)
    training_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    metrics: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)
    validation_metrics: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_deprecated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    deprecated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    deprecation_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Regulatory
    regulatory_status: Mapped[str] = mapped_column(String(100), default="research_only", nullable=False)
    intended_use: Mapped[str] = mapped_column(Text, nullable=False)
    limitations: Mapped[str] = mapped_column(Text, nullable=False)

    # Approval
    approved_by: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    approved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        UniqueConstraint("name", "version", name="uq_model_version"),
        Index("ix_model_versions_active", "name", "is_active"),
    )