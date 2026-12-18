"""Appointments API routes."""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.middleware.auth import get_current_user, require_roles, require_staff
from app.models import (
    User, Appointment, PatientProfile, DoctorProfile, NurseProfile,
    AppointmentStatus, AppointmentType, UserRole
)
from app.schemas.appointment import (
    AppointmentResponse, AppointmentCreate, AppointmentUpdate,
    AppointmentStatusUpdate, AppointmentListResponse,
)

router = APIRouter()


@router.get("", response_model=AppointmentListResponse)
async def list_appointments(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[AppointmentStatus] = None,
    date_range: Optional[str] = None,
    search: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List appointments with role-based filtering."""
    # Build base query with role-based filtering
    query = select(Appointment).options(
        selectinload(Appointment.patient).selectinload(PatientProfile.user),
        selectinload(Appointment.doctor).selectinload(DoctorProfile.user),
        selectinload(Appointment.nurse).selectinload(NurseProfile.user),
    )

    # Role-based filtering
    user_role = current_user.role.name if current_user.role else ""
    if user_role == UserRole.PATIENT.value:
        # Patients see only their own appointments
        stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
        result = await db.execute(stmt)
        patient = result.scalar_one_or_none()
        if not patient:
            raise HTTPException(status_code=404, detail="Patient profile not found")
        query = query.where(Appointment.patient_id == patient.id)
    elif user_role == UserRole.DOCTOR.value:
        # Doctors see their appointments
        stmt = select(DoctorProfile).where(DoctorProfile.user_id == current_user.id)
        result = await db.execute(stmt)
        doctor = result.scalar_one_or_none()
        if not doctor:
            raise HTTPException(status_code=404, detail="Doctor profile not found")
        query = query.where(Appointment.doctor_id == doctor.id)
    elif user_role == UserRole.NURSE.value:
        # Nurses see their appointments
        stmt = select(NurseProfile).where(NurseProfile.user_id == current_user.id)
        result = await db.execute(stmt)
        nurse = result.scalar_one_or_none()
        if not nurse:
            raise HTTPException(status_code=404, detail="Nurse profile not found")
        query = query.where(Appointment.nurse_id == nurse.id)
    # Admins see all appointments

    # Filters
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

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Apply pagination
    query = query.order_by(Appointment.scheduled_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    appointments = result.scalars().all()

    total_pages = (total + page_size - 1) // page_size

    return AppointmentListResponse(
        items=[AppointmentResponse.model_validate(a) for a in appointments],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1,
    )


@router.post("", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
async def create_appointment(
    data: AppointmentCreate,
    current_user: User = Depends(require_staff),
    db: AsyncSession = Depends(get_db),
):
    """Create a new appointment (staff only)."""
    # Validate patient
    stmt = select(PatientProfile).where(PatientProfile.id == data.patient_id, PatientProfile.is_deleted == False)
    result = await db.execute(stmt)
    patient = result.scalar_one_or_none()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    # Validate doctor
    stmt = select(DoctorProfile).where(DoctorProfile.id == data.doctor_id, DoctorProfile.is_deleted == False)
    result = await db.execute(stmt)
    doctor = result.scalar_one_or_none()
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")

    if not doctor.accepts_new_patients:
        raise HTTPException(status_code=400, detail="Doctor is not accepting new patients")

    if doctor.on_leave:
        raise HTTPException(status_code=400, detail="Doctor is on leave")

    if doctor.license_expiry < datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Doctor license has expired")

    # Validate nurse if provided
    if data.nurse_id:
        stmt = select(NurseProfile).where(NurseProfile.id == data.nurse_id, NurseProfile.is_deleted == False)
        result = await db.execute(stmt)
        nurse = result.scalar_one_or_none()
        if not nurse:
            raise HTTPException(status_code=404, detail="Nurse not found")

    # Check for conflicting appointments
    end_time = data.scheduled_at + __import__('datetime').timedelta(minutes=data.duration_minutes)
    stmt = select(Appointment).where(
        Appointment.doctor_id == data.doctor_id,
        Appointment.status.in_(["scheduled", "confirmed", "checked_in", "in_progress"]),
        Appointment.scheduled_at < end_time,
        Appointment.scheduled_at + __import__('datetime').timedelta(minutes=Appointment.duration_minutes) > data.scheduled_at,
    )
    result = await db.execute(stmt)
    conflict = result.scalar_one_or_none()
    if conflict:
        raise HTTPException(status_code=409, detail="Doctor has a conflicting appointment")

    # Generate appointment number
    from datetime import date
    today = date.today()
    count = await db.scalar(
        select(func.count(Appointment.id)).where(
            Appointment.created_at >= datetime(today.year, today.month, today.day, tzinfo=timezone.utc)
        )
    )
    appointment_number = f"APT-{today.strftime('%Y%m%d')}-{count + 1:04d}"

    # Create appointment
    appointment = Appointment(
        appointment_number=appointment_number,
        patient_id=data.patient_id,
        doctor_id=data.doctor_id,
        nurse_id=data.nurse_id,
        appointment_type=data.appointment_type,
        scheduled_at=data.scheduled_at,
        duration_minutes=data.duration_minutes,
        location=data.location,
        room_number=data.room_number,
        is_telehealth=data.is_telehealth,
        telehealth_link=data.telehealth_link,
        chief_complaint=data.chief_complaint,
        reason_for_visit=data.reason_for_visit,
        notes=data.notes,
        follow_up_required=data.follow_up_required,
        follow_up_notes=data.follow_up_notes,
        follow_up_within_days=data.follow_up_within_days,
    )
    db.add(appointment)
    await db.commit()
    await db.refresh(appointment)

    return AppointmentResponse.model_validate(appointment)


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get appointment by ID."""
    stmt = select(Appointment).where(Appointment.id == appointment_id).options(
        selectinload(Appointment.patient).selectinload(PatientProfile.user),
        selectinload(Appointment.doctor).selectinload(DoctorProfile.user),
        selectinload(Appointment.nurse).selectinload(NurseProfile.user),
    )
    result = await db.execute(stmt)
    appointment = result.scalar_one_or_none()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    # Check authorization
    user_role = current_user.role.name if current_user.role else ""
    if user_role == UserRole.PATIENT.value:
        stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
        result = await db.execute(stmt)
        patient = result.scalar_one_or_none()
        if appointment.patient_id != patient.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this appointment")
    elif user_role == UserRole.DOCTOR.value:
        stmt = select(DoctorProfile).where(DoctorProfile.user_id == current_user.id)
        result = await db.execute(stmt)
        doctor = result.scalar_one_or_none()
        if appointment.doctor_id != doctor.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this appointment")
    elif user_role == UserRole.NURSE.value:
        stmt = select(NurseProfile).where(NurseProfile.user_id == current_user.id)
        result = await db.execute(stmt)
        nurse = result.scalar_one_or_none()
        if appointment.nurse_id != nurse.id:
            raise HTTPException(status_code=403, detail="Not authorized to view this appointment")

    return AppointmentResponse.model_validate(appointment)


@router.patch("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: UUID,
    data: AppointmentUpdate,
    current_user: User = Depends(require_staff),
    db: AsyncSession = Depends(get_db),
):
    """Update appointment (staff only)."""
    stmt = select(Appointment).where(Appointment.id == appointment_id)
    result = await db.execute(stmt)
    appointment = result.scalar_one_or_none()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    # If rescheduling, check for conflicts
    if data.scheduled_at and data.scheduled_at != appointment.scheduled_at:
        duration = data.duration_minutes or appointment.duration_minutes
        end_time = data.scheduled_at + __import__('datetime').timedelta(minutes=duration)
        stmt = select(Appointment).where(
            Appointment.doctor_id == appointment.doctor_id,
            Appointment.id != appointment_id,
            Appointment.status.in_(["scheduled", "confirmed", "checked_in", "in_progress"]),
            Appointment.scheduled_at < end_time,
            Appointment.scheduled_at + __import__('datetime').timedelta(minutes=Appointment.duration_minutes) > data.scheduled_at,
        )
        result = await db.execute(stmt)
        conflict = result.scalar_one_or_none()
        if conflict:
            raise HTTPException(status_code=409, detail="Doctor has a conflicting appointment")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(appointment, field, value)

    await db.commit()
    await db.refresh(appointment)

    return AppointmentResponse.model_validate(appointment)


@router.patch("/{appointment_id}/status", response_model=AppointmentResponse)
async def update_appointment_status(
    appointment_id: UUID,
    data: AppointmentStatusUpdate,
    current_user: User = Depends(require_staff),
    db: AsyncSession = Depends(get_db),
):
    """Update appointment status (staff only)."""
    stmt = select(Appointment).where(Appointment.id == appointment_id)
    result = await db.execute(stmt)
    appointment = result.scalar_one_or_none()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    appointment.status = data.status

    # Set timestamps based on status
    now = datetime.now(timezone.utc)
    if data.status == "checked_in" and not appointment.check_in_at:
        appointment.check_in_at = now
    elif data.status == "in_progress" and not appointment.started_at:
        appointment.started_at = now
    elif data.status == "completed" and not appointment.completed_at:
        appointment.completed_at = now
    elif data.status == "cancelled" and not appointment.cancelled_at:
        appointment.cancelled_at = now
        appointment.cancelled_by = current_user.id
        appointment.cancellation_reason = data.reason
    elif data.status == "no_show" and not appointment.cancelled_at:
        appointment.cancelled_at = now
        appointment.cancellation_reason = "No show"

    await db.commit()
    await db.refresh(appointment)

    return AppointmentResponse.model_validate(appointment)


@router.delete("/{appointment_id}")
async def cancel_appointment(
    appointment_id: UUID,
    reason: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Cancel an appointment."""
    stmt = select(Appointment).where(Appointment.id == appointment_id)
    result = await db.execute(stmt)
    appointment = result.scalar_one_or_none()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    # Check authorization
    user_role = current_user.role.name if current_user.role else ""
    if user_role == UserRole.PATIENT.value:
        stmt = select(PatientProfile).where(PatientProfile.user_id == current_user.id)
        result = await db.execute(stmt)
        patient = result.scalar_one_or_none()
        if appointment.patient_id != patient.id:
            raise HTTPException(status_code=403, detail="Not authorized to cancel this appointment")

    appointment.status = "cancelled"
    appointment.cancelled_at = datetime.now(timezone.utc)
    appointment.cancelled_by = current_user.id
    appointment.cancellation_reason = reason or "Cancelled by user"

    await db.commit()

    return {"message": "Appointment cancelled"}


from sqlalchemy import func