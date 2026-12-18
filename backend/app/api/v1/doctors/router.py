"""Doctors API routes."""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.middleware.auth import get_current_user, require_doctor, require_admin, require_staff
from app.models import User, DoctorProfile, PatientProfile, Appointment, MedicalRecord, UserRole
from app.schemas.doctor import (
    DoctorProfileResponse, DoctorProfileCreate, DoctorProfileUpdate,
    DoctorDashboardResponse, PatientSummary, AppointmentSummary,
)

router = APIRouter()


@router.get("/dashboard", response_model=DoctorDashboardResponse)
async def get_doctor_dashboard(
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Get doctor dashboard data."""
    # Get doctor profile
    stmt = select(DoctorProfile).where(DoctorProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    doctor = result.scalar_one_or_none()

    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")

    # Get stats
    stmt = select(func.count(PatientProfile.id)).where(
        PatientProfile.primary_care_doctor_id == doctor.id
    )
    total_patients = await db.scalar(stmt) or 0

    # Today's appointments
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start.replace(hour=23, minute=59, second=59)
    stmt = select(func.count(Appointment.id)).where(
        Appointment.doctor_id == doctor.id,
        Appointment.scheduled_at >= today_start,
        Appointment.scheduled_at <= today_end
    )
    todays_appointments = await db.scalar(stmt) or 0

    # Pending records (draft/unsigned)
    stmt = select(func.count(MedicalRecord.id)).where(
        MedicalRecord.doctor_id == doctor.id,
        MedicalRecord.is_confidential == False  # Not reviewed
    )
    pending_records = await db.scalar(stmt) or 0

    # This week prescriptions
    week_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = week_start - __import__('datetime').timedelta(days=week_start.weekday())
    stmt = select(func.count()).select_from(
        select(1).where(
            # Prescription.where would go here
        ).subquery()
    )
    prescriptions_this_week = 0  # TODO: implement

    # Get today's appointments
    stmt = select(Appointment).where(
        Appointment.doctor_id == doctor.id,
        Appointment.scheduled_at >= today_start,
        Appointment.scheduled_at <= today_end
    ).options(
        selectinload(Appointment.patient).selectinload(PatientProfile.user)
    ).order_by(Appointment.scheduled_at)
    result = await db.execute(stmt)
    todays_appts = result.scalars().all()

    # Get recent patients
    stmt = select(PatientProfile).where(
        PatientProfile.primary_care_doctor_id == doctor.id
    ).options(
        selectinload(PatientProfile.user)
    ).order_by(PatientProfile.created_at.desc()).limit(5)
    result = await db.execute(stmt)
    recent_patients = result.scalars().all()

    # Get upcoming appointments
    stmt = select(Appointment).where(
        Appointment.doctor_id == doctor.id,
        Appointment.scheduled_at > datetime.now(timezone.utc),
        Appointment.status.in_(["scheduled", "confirmed"])
    ).options(
        selectinload(Appointment.patient).selectinload(PatientProfile.user)
    ).order_by(Appointment.scheduled_at).limit(5)
    result = await db.execute(stmt)
    upcoming_appts = result.scalars().all()

    from app.schemas.doctor import DoctorDashboardStats, AppointmentSummary, PatientSummary

    stats = DoctorDashboardStats(
        total_patients=total_patients,
        todays_appointments=todays_appointments,
        pending_records=pending_records,
        prescriptions_this_week=prescriptions_this_week,
    )

    return DoctorDashboardResponse(
        stats=stats,
        todays_appointments=[AppointmentSummary.model_validate(a) for a in todays_appts],
        recent_patients=[PatientSummary.model_validate(p) for p in recent_patients],
        upcoming_appointments=[AppointmentSummary.model_validate(a) for a in upcoming_appts],
    )


@router.get("/patients", response_model=List[PatientSummary])
async def list_doctor_patients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    sort_by: str = Query("name"),
    sort_order: str = Query("asc", regex="^(asc|desc)$"),
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """List doctor's assigned patients."""
    stmt = select(DoctorProfile).where(DoctorProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    doctor = result.scalar_one_or_none()

    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")

    query = select(PatientProfile).where(
        PatientProfile.primary_care_doctor_id == doctor.id
    ).options(
        selectinload(PatientProfile.user)
    )

    if search:
        query = query.join(User).where(
            or_(
                User.full_name.ilike(f"%{search}%"),
                PatientProfile.patient_number.ilike(f"%{search}%"),
            )
        )

    # Sorting
    if sort_by == "name":
        query = query.join(User).order_by(User.full_name.asc() if sort_order == "asc" else User.full_name.desc())
    elif sort_by == "last_visit":
        query = query.order_by(PatientProfile.updated_at.asc() if sort_order == "asc" else PatientProfile.updated_at.desc())

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    patients = result.scalars().all()

    return [PatientSummary.model_validate(p) for p in patients]


@router.get("/patients/list")
async def list_doctor_patients_simple(
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """Get simple list of doctor's patients for dropdowns."""
    stmt = select(DoctorProfile).where(DoctorProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    doctor = result.scalar_one_or_none()

    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")

    stmt = select(PatientProfile).where(
        PatientProfile.primary_care_doctor_id == doctor.id
    ).options(
        selectinload(PatientProfile.user)
    ).order_by(PatientProfile.patient_number)

    result = await db.execute(stmt)
    patients = result.scalars().all()

    return [
        {
            "id": p.id,
            "user": {"full_name": p.user.full_name},
            "patient_number": p.patient_number,
        }
        for p in patients
    ]


@router.get("/clinical-records", response_model=List)
async def list_doctor_clinical_records(
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=1, le=100),
    search: Optional[str] = None,
    record_type: Optional[str] = None,
    patient_id: Optional[UUID] = None,
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """List doctor's clinical records."""
    stmt = select(DoctorProfile).where(DoctorProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    doctor = result.scalar_one_or_none()

    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")

    query = select(MedicalRecord).where(
        MedicalRecord.doctor_id == doctor.id,
        MedicalRecord.is_deleted == False
    ).options(
        selectinload(MedicalRecord.patient).selectinload(PatientProfile.user),
        selectinload(MedicalRecord.appointment)
    )

    if record_type:
        query = query.where(MedicalRecord.record_type == record_type)
    if patient_id:
        query = query.where(MedicalRecord.patient_id == patient_id)
    if search:
        query = query.where(
            or_(
                MedicalRecord.title.ilike(f"%{search}%"),
                MedicalRecord.description.ilike(f"%{search}%"),
            )
        )

    query = query.order_by(MedicalRecord.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    records = result.scalars().all()

    return records


@router.get("/appointments", response_model=List)
async def list_doctor_appointments(
    page: int = Query(1, ge=1),
    page_size: int = Query(15, ge=1, le=100),
    status: Optional[str] = None,
    date_range: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(require_doctor),
    db: AsyncSession = Depends(get_db),
):
    """List doctor's appointments."""
    stmt = select(DoctorProfile).where(DoctorProfile.user_id == current_user.id)
    result = await db.execute(stmt)
    doctor = result.scalar_one_or_none()

    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor profile not found")

    query = select(Appointment).where(
        Appointment.doctor_id == doctor.id
    ).options(
        selectinload(Appointment.patient).selectinload(PatientProfile.user),
        selectinload(Appointment.nurse).selectinload(DoctorProfile.user)
    )

    if status:
        query = query.where(Appointment.status == status)

    if date_range:
        now = datetime.now(timezone.utc)
        if date_range == "today":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            end = start.replace(hour=23, minute=59, second=59)
            query = query.where(Appointment.scheduled_at >= start, Appointment.scheduled_at <= end)
        elif date_range == "week":
            start = now - __import__('datetime').timedelta(days=now.weekday())
            start = start.replace(hour=0, minute=0, second=0, microsecond=0)
            end = start + __import__('datetime').timedelta(days=6, hours=23, minutes=59, seconds=59)
            query = query.where(Appointment.scheduled_at >= start, Appointment.scheduled_at <= end)
        elif date_range == "month":
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            if now.month == 12:
                end = start.replace(year=now.year + 1, month=1)
            else:
                end = start.replace(month=now.month + 1)
            end = end - __import__('datetime').timedelta(seconds=1)
            query = query.where(Appointment.scheduled_at >= start, Appointment.scheduled_at <= end)

    if search:
        query = query.join(PatientProfile).join(User).where(
            or_(
                User.full_name.ilike(f"%{search}%"),
                Appointment.appointment_number.ilike(f"%{search}%"),
            )
        )

    query = query.order_by(Appointment.scheduled_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    appointments = result.scalars().all()

    return appointments