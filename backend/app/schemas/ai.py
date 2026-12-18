"""AI/ML schemas."""
from datetime import datetime
from typing import Optional, List, Dict, Any
from uuid import UUID
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class IntentType(str, Enum):
    SYMPTOM_INQUIRY = "symptom_inquiry"
    CONDITION_INFO = "condition_info"
    MEDICATION_INFO = "medication_info"
    TREATMENT_INFO = "treatment_info"
    PREVENTION_INFO = "prevention_info"
    LIFESTYLE_ADVICE = "lifestyle_advice"
    EMERGENCY_GUIDANCE = "emergency_guidance"
    APPOINTMENT_GUIDANCE = "appointment_guidance"
    GENERAL_HEALTH = "general_health"
    UNSUPPORTED = "unsupported"


class RiskLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    EMERGENCY = "emergency"


class HealthRiskAssessmentRequest(BaseModel):
    patient_id: Optional[UUID] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    bmi: Optional[float] = None
    systolic_bp: Optional[float] = None
    diastolic_bp: Optional[float] = None
    heart_rate: Optional[float] = None
    temperature: Optional[float] = None
    oxygen_saturation: Optional[float] = None
    smoking_status: str = "never"
    alcohol_consumption: str = "none"
    physical_activity: str = "sedentary"
    family_history_cvd: bool = False
    family_history_diabetes: bool = False
    family_history_cancer: bool = False
    existing_conditions: List[str] = []
    medications: List[str] = []
    allergies: List[str] = []


class HealthRiskAssessmentResponse(BaseModel):
    assessment_id: UUID
    assessment_number: str
    risk_score: float
    risk_category: str
    confidence: float
    feature_contributions: Dict[str, float]
    model_version: str
    warnings: List[str]
    disclaimer: str
    requires_clinical_review: bool
    created_at: datetime


class HealthInsightsRequest(BaseModel):
    patient_id: Optional[UUID] = None
    time_window_days: Optional[int] = 90
    limit: Optional[int] = 100


class HealthInsightsResponse(BaseModel):
    assessment_id: UUID
    assessment_number: str
    trends: List[Dict[str, Any]]
    anomalies: List[Dict[str, Any]]
    insights: List[Dict[str, Any]]
    summary: str
    model_version: str
    disclaimer: str
    created_at: datetime


class DocumentProcessingRequest(BaseModel):
    document_id: UUID
    generate_summary: bool = True
    extract_structure: bool = True


class DocumentProcessingResponse(BaseModel):
    document_id: UUID
    extracted_text: str
    structure: Dict[str, Any]
    summary: Optional[str] = None
    key_findings: List[str] = []
    critical_values: List[Dict[str, Any]] = []
    confidence: float
    model_version: str
    disclaimer: str


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)


class ChatResponse(BaseModel):
    response: str
    intent: IntentType
    risk_level: RiskLevel
    disclaimer: str
    suggested_actions: List[str]
    resources: List[Dict[str, str]]
    requires_professional_consultation: bool
    model_version: str
    generated_at: datetime


class ModelVersionResponse(BaseModel):
    id: UUID
    name: str
    version: str
    model_type: str
    framework: str
    model_path: str
    config_path: Optional[str] = None
    preprocessing_path: Optional[str] = None
    training_dataset: str
    training_date: datetime
    metrics: Dict[str, Any]
    validation_metrics: Dict[str, Any]
    is_active: bool
    is_deprecated: bool
    deprecated_at: Optional[datetime] = None
    deprecation_reason: Optional[str] = None
    regulatory_status: str
    intended_use: str
    limitations: str
    approved_by: Optional[UUID] = None
    approved_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)