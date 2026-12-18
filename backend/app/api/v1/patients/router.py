"""Patients API routes."""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.middleware.auth import get_current_user, require_roles
from app.models import User, PatientProfile, DoctorProfile, Appointment, MedicalRecord, Medication, Allergy, VitalSigns, UploadedDocument, Notification, AIAssessment, UserRole
from app.schemas.patient import (
    PatientProfileResponse, PatientProfileCreate, PatientProfileUpdate,
    PatientDashboardResponse, MedicalRecordSummary,
    AppointmentSummary, VitalSignsSummary, NotificationSummary,
)

router = APIRouter()


@router.get("/dashboard", response_model=PatientDashboardResponse)
async def get_patient_dashboard(
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient dashboard data."""
    # Get patient profile
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id).options(
        selectinload(PatientProfile.primary_care_doctor).selectinload(DoctorProfile.user)
    )
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    # Get stats
    # Total appointments
    stmt = select(func.count(Appointment.id)).where(Appointment.patient_id == patient.id)
    total_appointments = await db.scalar(stmt) or 0

    # Upcoming appointments
    stmt = select(func.count(Appointment.id)).where(
        Appointment.patient_id == patient.id,
        Appointment.scheduled_at > datetime.now(timezone.utc),
        Appointment.status.in_(["scheduled", "confirmed"])
    )
    upcoming_appointments = await db.scalar(stmt) or 0

    # Recent medical records
    stmt = select(func.count(MedicalRecord.id)).where(
        MedicalRecord.patient_id == patient.id
    )
    recent_medical_records = await db.scalar(stmt) or 0

    # Recent vital signs
    stmt = select(func.count(VitalSigns.id)).where(VitalSigns.patient_id == patient.id)
    recent_vital_signs = await db.scalar(stmt) or 0

    # Unread notifications
    stmt = select(func.count(Notification.id)).where(
        Notification.patient_id == patient.id,
        Notification.is_read == False
    )
    unread_notifications = await db.scalar(stmt) or 0

    # Get upcoming appointments
    stmt = select(Appointment).where(
        Appointment.patient_id == patient.id,
        Appointment.scheduled_at > datetime.now(timezone.utc),
        Appointment.status.in_(["scheduled", "confirmed"])
    ).options(
        selectinload(Appointment.doctor).selectinload(DoctorProfile.user)
    ).order_by(Appointment.scheduled_at).limit(5)
    result = await db.execute(stmt)
    upcoming_appts = result.scalars().all()

    # Get recent medical records
    stmt = select(MedicalRecord).where(
        MedicalRecord.patient_id == patient.id
    ).options(
        selectinload(MedicalRecord.doctor).selectinload(DoctorProfile.user)
    ).order_by(MedicalRecord.created_at.desc()).limit(5)
    result = await db.execute(stmt)
    recent_records = result.scalars().all()

    # Get recent vital signs
    stmt = select(VitalSigns).where(
        VitalSigns.patient_id == patient.id
    ).order_by(VitalSigns.recorded_at.desc()).limit(5)
    result = await db.execute(stmt)
    recent_vitals = result.scalars().all()

    # Get recent notifications
    stmt = select(Notification).where(
        Notification.patient_id == patient.id
    ).order_by(Notification.created_at.desc()).limit(5)
    result = await db.execute(stmt)
    recent_notifications = result.scalars().all()

    # Get AI assessments
    stmt = select(AIAssessment).where(
        AIAssessment.patient_id == patient.id
    ).order_by(AIAssessment.created_at.desc()).limit(3)
    result = await db.execute(stmt)
    ai_assessments = result.scalars().all()

    # Build response
    from app.schemas.patient import (
        PatientDashboardStats, AppointmentSummary, MedicalRecordSummary,
        VitalSignsSummary, NotificationSummary
    )

    stats = PatientDashboardStats(
        total_appointments=total_appointments,
        upcoming_appointments=upcoming_appointments,
        recent_medical_records=recent_medical_records,
        recent_vital_signs=recent_vital_signs,
        unread_notifications=unread_notifications,
    )

    return PatientDashboardResponse(
        stats=stats,
        upcoming_appointments=[AppointmentSummary.model_validate(a) for a in upcoming_appts],
        recent_medical_records=[MedicalRecordSummary.model_validate(r) for r in recent_records],
        recent_vital_signs=[VitalSignsSummary.model_validate(v) for v in recent_vitals],
        recent_notifications=[NotificationSummary.model_validate(n) for n in recent_notifications],
        health_insights=[a for a in ai_assessments],
    )


@router.get("/profile", response_model=PatientProfileResponse)
async def get_patient_profile(
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get current patient's profile."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id).options(
        selectinload(PatientProfile.primary_care_doctor).selectinload(DoctorProfile.user)
    )
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    return PatientProfileResponse.model_validate(patient)


@router.patch("/profile", response_model=PatientProfileResponse)
async def update_patient_profile(
    data: PatientProfileUpdate,
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Update current patient's profile."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(patient, field, value)

    await db.commit()
    await db.refresh(patient)

    return PatientProfileResponse.model_validate(patient)


@router.get("/medical-records", response_model=List[MedicalRecordSummary])
async def get_patient_medical_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    record_type: Optional[str] = None,
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient's medical records."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    query = select(MedicalRecord).where(
        MedicalRecord.patient_id == patient.id,
        MedicalRecord.is_deleted == False
    ).options(
        selectinload(MedicalRecord.doctor).selectinload(DoctorProfile.user)
    )

    if record_type:
        query = query.where(MedicalRecord.record_type == record_type)

    query = query.order_by(MedicalRecord.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    records = result.scalars().all()

    return [MedicalRecordSummary.model_validate(r) for r in records]


@router.get("/appointments", response_model=List[AppointmentSummary])
async def get_patient_appointments(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = None,
    include_cancelled: bool = False,
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient's appointments."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    query = select(Appointment).where(
        Appointment.patient_id == patient.id,
    ).options(
        selectinload(Appointment.doctor).selectinload(DoctorProfile.user),
        selectinload(Appointment.nurse).selectinload(DoctorProfile.user),
    )

    if not include_cancelled:
        query = query.where(Appointment.status != "cancelled")

    if status:
        query = query.where(Appointment.status == status)

    query = query.order_by(Appointment.scheduled_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    appointments = result.scalars().all()

    return [AppointmentSummary.model_validate(a) for a in appointments]


@router.get("/vitals/history", response_model=List[VitalSignsSummary])
async def get_patient_vitals_history(
    time_range: str = Query("3m", regex="^(1m|3m|6m|1y)$"),
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient's vital signs history."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    # Calculate date range
    from datetime import timedelta
    now = datetime.now(timezone.utc)
    if time_range == "1m":
        start_date = now - timedelta(days=30)
    elif time_range == "3m":
        start_date = now - timedelta(days=90)
    elif time_range == "6m":
        start_date = now - timedelta(days=180)
    else:
        start_date = now - timedelta(days=365)

    query = select(VitalSigns).where(
        VitalSigns.patient_id == patient.id,
        VitalSigns.recorded_at >= start_date
    ).order_by(VitalSigns.recorded_at.desc())

    result = await db.execute(query)
    vitals = result.scalars().all()

    return [VitalSignsSummary.model_validate(v) for v in vitals]


@router.get("/documents", response_model=List)
async def get_patient_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    document_type: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient's documents."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    query = select(UploadedDocument).where(
        UploadedDocument.patient_id == patient.id,
        UploadedDocument.is_deleted == False
    )

    if document_type:
        query = query.where(UploadedDocument.document_type == document_type)
    if status:
        query = query.where(UploadedDocument.status == status)

    query = query.order_by(UploadedDocument.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    documents = result.scalars().all()

    return documents


@router.post("/documents/upload")
async def upload_document(
    # file: UploadFile = File(...),
    # document_type: DocumentType = Form(...),
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Upload a document."""
    # TODO: Implement file upload
    raise HTTPException(status_code=501, detail="Not implemented")


@router.get("/notifications", response_model=List[NotificationSummary])
async def get_patient_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    type: Optional[str] = None,
    priority: Optional[str] = None,
    is_read: Optional[bool] = None,
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient's notifications."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    query = select(Notification).where(Notification.patient_id == patient.id)

    if type:
        query = query.where(Notification.type == type)
    if priority:
        query = query.where(Notification.priority == priority)
    if is_read is not None:
        query = query.where(Notification.is_read == is_read)

    query = query.order_by(Notification.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    notifications = result.scalars().all()

    return [NotificationSummary.model_validate(n) for n in notifications]


@router.patch("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: UUID,
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Mark notification as read."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    stmt = select(Notification).where(
        Notification.id == notification_id,
        Notification.patient_id == patient.id
    )
    result = await db.execute(stmt)
    notification = result.scalar_one_or_none()

    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    notification.is_read = True
    notification.read_at = datetime.now(timezone.utc)
    await db.commit()

    return {"message": "Notification marked as read"}


@router.patch("/notifications/read-all")
async def mark_all_notifications_read(
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Mark all notifications as read."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    stmt = select(Notification).where(
        Notification.patient_id == patient.id,
        Notification.is_read == False
    )
    result = await db.execute(stmt)
    notifications = result.scalars().all()

    for notification in notifications:
        notification.is_read = True
        notification.read_at = datetime.now(timezone.utc)

    await db.commit()

    return {"message": f"Marked {len(notifications)} notifications as read"}


@router.get("/ai-assessments", response_model=List)
async def get_patient_ai_assessments(
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient's AI assessments."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    stmt = select(AIAssessment).where(
        AIAssessment.patient_id == patient.id
    ).order_by(AIAssessment.created_at.desc())

    result = await db.execute(stmt)
    assessments = result.scalars().all()

    return assessments


# Medications
@router.get("/medications", response_model=List)
async def get_patient_medications(
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient's current medications."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    stmt = select(Medication).where(
        Medication.patient_id == patient.id,
        Medication.is_active == True
    ).order_by(Medication.started_at.desc())

    result = await db.execute(stmt)
    medications = result.scalars().all()

    return medications


# Allergies
@router.get("/allergies", response_model=List)
async def get_patient_allergies(
    current_user: User = Depends(require_roles("patient")),
    db: AsyncSession = Depends(get_db),
):
    """Get patient's allergies."""
    stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    stmt = select(Allergy).where(
        Allergy.patient_id == patient.id,
        Allergy.is_active == True
    ).order_by(Allergy.created_at.desc())

    result = await db.execute(stmt)
    allergies = result.scalars().all()

    return allergies