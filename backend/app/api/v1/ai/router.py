"""AI/ML API routes."""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.middleware.auth import get_current_user, require_roles, require_admin
from app.models import User, AIAssessment, ModelVersion, PatientProfile, UserRole
from app.schemas.ai import (
    HealthRiskAssessmentRequest, HealthRiskAssessmentResponse,
    HealthInsightsRequest, HealthInsightsResponse,
    DocumentProcessingRequest, DocumentProcessingResponse,
    ChatRequest, ChatResponse,
    ModelVersionResponse,
)
from app.ml import (
    health_risk_assessor, HealthRiskInput,
    health_insights_generator, VitalSignsPoint,
    document_processor, ExtractedText,
    healthcare_chat_assistant,
)

router = APIRouter()


@router.post("/health-risk", response_model=HealthRiskAssessmentResponse)
async def assess_health_risk(
    data: HealthRiskAssessmentRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Assess health risk using ML model."""
    # Check permissions - patients can only assess themselves, doctors/nurses can assess assigned patients
    if current_user.role_id == (await db.scalar(select(Role.id).where(Role.name == UserRole.PATIENT.value))):
        # Patient can only assess themselves
        patient_id = current_user.id
    else:
        # Staff needs to specify patient_id
        patient_id = data.patient_id

    # Get patient profile
    stmt = select(PatientProfile).where(PatientProfile.user_id == patient_id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Check authorization for staff
    if current_user.role_id != (await db.scalar(select(Role.id).where(Role.name == UserRole.PATIENT.value))):
        # TODO: Check if doctor/nurse has access to this patient
        pass

    # Prepare input for ML model
    input_data = HealthRiskInput(
        age=data.age or patient.calculate_age() if hasattr(patient, 'calculate_age') else 0,
        gender=data.gender or patient.user.gender if patient.user else "other",
        bmi=data.bmi or patient.bmi,
        systolic_bp=data.systolic_bp,
        diastolic_bp=data.diastolic_bp,
        heart_rate=data.heart_rate,
        temperature=data.temperature,
        oxygen_saturation=data.oxygen_saturation,
        smoking_status=data.smoking_status,
        alcohol_consumption=data.alcohol_consumption,
        physical_activity=data.physical_activity,
        family_history_cvd=data.family_history_cvd,
        family_history_diabetes=data.family_history_diabetes,
        family_history_cancer=data.family_history_cancer,
        existing_conditions=data.existing_conditions,
        medications=data.medications,
        allergies=data.allergies,
    )

    # Validate input
    warnings = health_risk_assessor.validate_input(input_data)

    # Run assessment
    result = health_risk_assessor.assess_risk(input_data)

    # Save assessment to database
    assessment = AIAssessment(
        patient_id=patient.id,
        requested_by_user_id=current_user.id,
        assessment_type="health_risk",
        status="completed",
        input_data=input_data.__dict__,
        input_data_hash=str(hash(str(input_data.__dict__))),
        model_name=health_risk_assessor.MODEL_NAME,
        model_version=health_risk_assessor.MODEL_VERSION,
        result={
            "risk_score": result.risk_score,
            "risk_category": result.risk_category,
            "confidence": result.confidence,
        },
        risk_score=result.risk_score,
        risk_category=result.risk_category,
        confidence_score=result.confidence,
        explanation={
            "feature_contributions": result.feature_contributions,
            "warnings": warnings,
        },
        feature_contributions=result.feature_contributions,
        processing_completed_at=datetime.now(timezone.utc),
        disclaimer_shown=True,
    )
    db.add(assessment)
    await db.commit()
    await db.refresh(assessment)

    return HealthRiskAssessmentResponse(
        assessment_id=assessment.id,
        assessment_number=assessment.assessment_number,
        risk_score=result.risk_score,
        risk_category=result.risk_category,
        confidence=result.confidence,
        feature_contributions=result.feature_contributions,
        model_version=result.model_version,
        warnings=warnings,
        disclaimer=result.disclaimer,
        requires_clinical_review=True,
        created_at=assessment.created_at,
    )


@router.post("/health-insights", response_model=HealthInsightsResponse)
async def generate_health_insights(
    data: HealthInsightsRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate health insights from vital signs history."""
    # Get patient
    if current_user.role_id == (await db.scalar(select(Role.id).where(Role.name == UserRole.PATIENT.value))):
        patient_id = current_user.id
    else:
        patient_id = data.patient_id

    stmt = select(PatientProfile).where(PatientProfile.user_id == patient_id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Get vital signs history
    stmt = select(VitalSigns).where(
        VitalSigns.patient_id == patient.id
    ).order_by(VitalSigns.recorded_at.desc()).limit(data.limit or 100)

    result = await db.execute(stmt)
    vitals_records = result.scalars().all()

    # Convert to VitalSignsPoint objects
    vitals_data = []
    for v in vitals_records:
        vitals_data.append(VitalSignsPoint(
            timestamp=v.recorded_at,
            temperature_celsius=v.temperature_celsius,
            heart_rate_bpm=v.heart_rate_bpm,
            respiratory_rate_bpm=v.respiratory_rate_bpm,
            systolic_bp_mmhg=v.systolic_bp_mmhg,
            diastolic_bp_mmhg=v.diastolic_bp_mmhg,
            oxygen_saturation_pct=v.oxygen_saturation_pct,
            weight_kg=v.weight_kg,
            height_cm=v.height_cm,
            bmi=v.bmi,
            pain_scale=v.pain_scale,
            glasgow_coma_scale=v.glasgow_coma_scale,
        ))

    # Generate insights
    insights_result = health_insights_generator.analyze_vitals_history(
        vitals_data,
        time_window_days=data.time_window_days or 90
    )

    # Save assessment
    assessment = AIAssessment(
        patient_id=patient.id,
        requested_by_user_id=current_user.id,
        assessment_type="trend_analysis",
        status="completed",
        input_data={
            "time_window_days": data.time_window_days or 90,
            "data_points": len(vitals_data),
        },
        input_data_hash=str(hash(str(len(vitals_data)))),
        model_name=health_insights_generator.__class__.__name__,
        model_version=health_insights_generator.MODEL_VERSION,
        result=insights_result,
        processing_completed_at=datetime.now(timezone.utc),
        disclaimer_shown=True,
    )
    db.add(assessment)
    await db.commit()
    await db.refresh(assessment)

    return HealthInsightsResponse(
        assessment_id=assessment.id,
        assessment_number=assessment.assessment_number,
        trends=insights_result.get("trends", []),
        anomalies=insights_result.get("anomalies", []),
        insights=insights_result.get("insights", []),
        summary=insights_result.get("summary", ""),
        model_version=health_insights_generator.MODEL_VERSION,
        disclaimer=("Insights are generated by AI for informational purposes only. "
                   "Clinical review is required before any medical decisions."),
        created_at=assessment.created_at,
    )


@router.post("/document-summary", response_model=DocumentProcessingResponse)
async def process_document(
    data: DocumentProcessingRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Process uploaded document for text extraction and summarization."""
    # This would integrate with the document upload system
    # For now, return a placeholder
    raise HTTPException(status_code=501, detail="Document processing requires file upload endpoint")


@router.post("/chat", response_model=ChatResponse)
async def healthcare_chat(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    """Healthcare educational chat assistant."""
    # Generate response
    response = healthcare_chat_assistant.generate_response(data.message)

    return ChatResponse(
        response=response.response,
        intent=response.intent,
        risk_level=response.risk_level,
        disclaimer=response.disclaimer,
        suggested_actions=response.suggested_actions,
        resources=response.resources,
        requires_professional_consultation=response.requires_professional_consultation,
        model_version=response.model_version,
        generated_at=response.generated_at,
    )


@router.get("/models", response_model=List[ModelVersionResponse])
async def list_models(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all model versions (admin only)."""
    stmt = select(ModelVersion).order_by(ModelVersion.created_at.desc())
    result = await db.execute(stmt)
    models = result.scalars().all()

    return [ModelVersionResponse.model_validate(m) for m in models]


@router.post("/models", response_model=ModelVersionResponse, status_code=status.HTTP_201_CREATED)
async def register_model(
    data: dict,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Register a new model version (admin only)."""
    model = ModelVersion(
        name=data["name"],
        version=data["version"],
        model_type=data["model_type"],
        framework=data["framework"],
        model_path=data["model_path"],
        config_path=data.get("config_path"),
        preprocessing_path=data.get("preprocessing_path"),
        training_dataset=data["training_dataset"],
        training_date=datetime.fromisoformat(data["training_date"]),
        metrics=data.get("metrics", {}),
        validation_metrics=data.get("validation_metrics", {}),
        is_active=data.get("is_active", False),
        regulatory_status=data.get("regulatory_status", "research_only"),
        intended_use=data["intended_use"],
        limitations=data["limitations"],
    )
    db.add(model)
    await db.commit()
    await db.refresh(model)

    return ModelVersionResponse.model_validate(model)


from app.models import Role, VitalSigns