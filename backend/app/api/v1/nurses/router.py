"""Nurses API routes."""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.middleware.auth import get_current_user, require_nurse, require_admin, require_staff
from app.models import User, NurseProfile, PatientProfile, Appointment, VitalSigns, NursingAssessment, MedicationAdministration, UserRole
from app.schemas.nurse import (
    NurseProfileResponse, NurseDashboardResponse,
    PatientSummary, AppointmentSummary,
)

router = APIRouter()


@router.get("/dashboard", response_model=NurseDashboardResponse)
async def get_nurse_dashboard(
    current_user: User = Depends(require_nurse),
    db: AsyncSession = Depends(get_db),
):
    """Get nurse dashboard data."""
    # Get nurse profile
    stmt = select(NurseProfile).where(NurseProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    nurse = result.scalar_one_or_none()

    if not nurse:
        raise HTTPException(status_code=404, detail="Nurse profile not found")

    # Get assigned patients count
    stmt = select(func.count()).select_from(
        select(1).where(
            # nurse_patient_assignments.c.nurse_id == nurse.id
        ).subquery()
    )
    assigned_patients = await db.scalar(stmt) or 0

    # Today's appointments
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start.replace(hour=23, minute=59, second=59)
    stmt = select(func.count(Appointment.id)).where(
        Appointment.nurse_id == nurse.id,
        Appointment.scheduled_at >= today_start,
        Appointment.scheduled_at <= today_end
    )
    todays_appointments = await db.scalar(stmt) or 0

    # Vitals due today
    stmt = select(func.count(VitalSigns.id)).where(
        VitalSigns.recorded_by_nurse_id == nurse.id,
        VitalSigns.recorded_at >= today_start,
        VitalSigns.recorded_at <= today_end
    )
    vitals_due_today = await db.scalar(stmt) or 0

    # Meds due this shift (simplified)
    meds_due_this_shift = 0

    # Get today's appointments
    stmt = select(Appointment).where(
        Appointment.nurse_id == nurse.id,
        Appointment.scheduled_at >= today_start,
        Appointment.scheduled_at <= today_end
    ).options(
        selectinload(Appointment.patient).selectinload(PatientProfile.user)
    ).order_by(Appointment.scheduled_at)
    result = await db.execute(stmt)
    todays_appts = result.scalars().all()

    # Get assigned patients (simplified)
    assigned_patient_list = []  # TODO: join nurse_patient_assignments

    # Get vitals due
    vitals_due = []

    from app.schemas.nurse import NurseDashboardStats, AppointmentSummary, PatientSummary

    stats = NurseDashboardStats(
        assigned_patients=assigned_patients,
        todays_appointments=todays_appointments,
        vitals_due_today=vitals_due_today,
        meds_due_this_shift=meds_due_this_shift,
    )

    return NurseDashboardResponse(
        stats=stats,
        todays_appointments=[AppointmentSummary.model_validate(a) for a in todays_appts],
        assigned_patients=[PatientSummary.model_validate(p) for p in assigned_patient_list],
        vitals_due=[],
    )


@router.get("/assigned-patients", response_model=List[PatientSummary])
async def list_nurse_assigned_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    current_user: User = Depends(require_nurse),
    db: AsyncSession = Depends(get_db),
):
    """List nurse's assigned patients."""
    stmt = select(NurseProfile).where(NurseProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    nurse = result.scalar_one_or_none()

    if not nurse:
        raise HTTPException(status_code=404, detail="Nurse profile not found")

    # TODO: Join nurse_patient_assignments
    query = select(PatientProfile).options(selectinload(PatientProfile.user))
    query = query.offset((page - 1) * page_size).limit(page_size)

    if search:
        query = query.join(User).where(User.full_name.ilike(f"%{search}%"))

    result = await db.execute(query)
    patients = result.scalars().all()

    return [PatientSummary.model_validate(p) for p in patients]


@router.get("/vital-signs", response_model=List)
async def list_nurse_vital_signs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    patient_id: Optional[UUID] = None,
    date_range: str = Query("today", regex="^(today|week|month|all)$"),
    current_user: User = Depends(require_nurse),
    db: AsyncSession = Depends(get_db),
):
    """List vital signs recorded by nurse."""
    stmt = select(NurseProfile).where(NurseProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    nurse = result.scalar_one_or_none()

    if not nurse:
        raise HTTPException(status_code=404, detail="Nurse profile not found")

    query = select(VitalSigns).where(
        VitalSigns.recorded_by_nurse_id == nurse.id
    ).options(
        selectinload(VitalSigns.patient).selectinload(PatientProfile.user)
    )

    if patient_id:
        query = query.where(VitalSigns.patient_id == patient_id)

    # Date filtering
    now = datetime.now(timezone.utc)
    if date_range == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        query = query.where(VitalSigns.recorded_at >= start)
    elif date_range == "week":
        start = now - __import__('datetime').timedelta(days=7)
        query = query.where(VitalSigns.recorded_at >= start)
    elif date_range == "month":
        start = now - __import__('datetime').timedelta(days=30)
        query = query.where(VitalSigns.recorded_at >= start)

    query = query.order_by(VitalSigns.recorded_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    vitals = result.scalars().all()

    return vitals


@router.get("/nursing-assessments", response_model=List)
async def list_nurse_nursing_assessments(
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=1, le=100),
    patient_id: Optional[UUID] = None,
    status: Optional[str] = None,
    current_user: User = Depends(require_nurse),
    db: AsyncSession = Depends(get_db),
):
    """List nurse's nursing assessments."""
    stmt = select(NurseProfile).where(NurseProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    nurse = result.scalar_one_or_none()

    if not nurse:
        raise HTTPException(status_code=404, detail="Nurse profile not found")

    query = select(NursingAssessment).where(
        NursingAssessment.nurse_id == nurse.id
    ).options(
        selectinload(NursingAssessment.patient).selectinload(PatientProfile.user),
        selectinload(NursingAssessment.appointment)
    )

    if patient_id:
        query = query.where(NursingAssessment.patient_id == patient_id)
    if status:
        query = query.where(NursingAssessment.status == status)

    query = query.order_by(NursingAssessment.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    assessments = result.scalars().all()

    return assessments


@router.get("/medication-administration", response_model=List)
async def list_nurse_medication_administration(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    patient_id: Optional[UUID] = None,
    status: Optional[str] = None,
    date_range: str = Query("today", regex="^(today|week|month|all)$"),
    current_user: User = Depends(require_nurse),
    db: AsyncSession = Depends(get_db),
):
    """List nurse's medication administration records."""
    stmt = select(NurseProfile).where(NurseProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    nurse = result.scalar_one_or_none()

    if not nurse:
        raise HTTPException(status_code=404, detail="Nurse profile not found")

    query = select(MedicationAdministration).where(
        MedicationAdministration.administered_by_nurse_id == nurse.id
    ).options(
        selectinload(MedicationAdministration.patient).selectinload(PatientProfile.user),
        selectinload(MedicationAdministration.prescription)
    )

    if patient_id:
        query = query.where(MedicationAdministration.patient_id == patient_id)
    if status:
        query = query.where(MedicationAdministration.status == status)

    # Date filtering
    now = datetime.now(timezone.utc)
    if date_range == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        end = start.replace(hour=23, minute=59, second=59)
        query = query.where(MedicationAdministration.scheduled_at >= start, MedicationAdministration.scheduled_at <= end)
    elif date_range == "week":
        start = now - __import__('datetime').timedelta(days=7)
        query = query.where(MedicationAdministration.scheduled_at >= start)
    elif date_range == "month":
        start = now - __import__('datetime').timedelta(days=30)
        query = query.where(MedicationAdministration.scheduled_at >= start)

    query = query.order_by(MedicationAdministration.scheduled_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    medications = result.scalars().all()

    return medications


@router.patch("/medication-administration/{admin_id}/administer")
async def administer_medication(
    admin_id: UUID,
    data: dict,
    current_user: User = Depends(require_nurse),
    db: AsyncSession = Depends(get_db),
):
    """Record medication as administered."""
    stmt = select(MedicationAdministration).where(
        MedicationAdministration.id == admin_id,
        MedicationAdministration.administered_by_nurse_id == current_user.id  # This should be nurse profile ID
    )
    result = await db.execute(stmt)
    med = result.scalar_one_or_none()

    if not med:
        raise HTTPException(status_code=404, detail="Medication administration not found")

    med.administered_at = datetime.now(timezone.utc)
    med.status = "administered"
    med.notes = data.get("notes")
    med.site = data.get("site")
    med.method = data.get("method")

    await db.commit()

    return {"message": "Medication recorded as administered"}


@router.patch("/medication-administration/{admin_id}/hold")
async def hold_medication(
    admin_id: UUID,
    data: dict,
    current_user: User = Depends(require_nurse),
    db: AsyncSession = Depends(get_db),
):
    """Hold medication."""
    stmt = select(MedicationAdministration).where(
        MedicationAdministration.id == admin_id,
        MedicationAdministration.administered_by_nurse_id == current_user.id
    )
    result = await db.execute(stmt)
    med = result.scalar_one_or_none()

    if not med:
        raise HTTPException(status_code=404, detail="Medication administration not found")

    med.status = "held"
    med.hold_reason = data.get("reason")

    await db.commit()

    return {"message": "Medication held"}


@router.patch("/medication-administration/{admin_id}/refuse")
async def refuse_medication(
    admin_id: UUID,
    data: dict,
    current_user: User = Depends(require_nurse),
    db: AsyncSession = Depends(get_db),
):
    """Record patient refusal."""
    stmt = select(MedicationAdministration).where(
        MedicationAdministration.id == admin_id,
        MedicationAdministration.administered_by_nurse_id == current_user.id
    )
    result = await db.execute(stmt)
    med = result.scalar_one_or_none()

    if not med:
        raise HTTPException(status_code=404, detail="Medication administration not found")

    med.status = "refused"
    med.refusal_reason = data.get("reason")

    await db.commit()

    return {"message": "Medication refusal recorded"}