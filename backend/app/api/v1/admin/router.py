"""Admin API routes."""
from typing import Optional, List
from uuid import UUID
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.middleware.auth import get_current_user, require_admin
from app.models import User, DoctorProfile, NurseProfile, Appointment, AuditLog, UserRole, UserStatus
from app.schemas.admin import (
    AdminDashboardResponse, AdminStats,
)

router = APIRouter()


@router.get("/dashboard", response_model=AdminDashboardResponse)
async def get_admin_dashboard(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get admin dashboard data."""
    # Get stats
    stmt = select(func.count(User.id)).where(User.is_deleted == False)
    total_users = await db.scalar(stmt) or 0

    stmt = select(func.count(User.id)).where(
        User.is_deleted == False,
        User.role_id == select(Role.id).where(Role.name == UserRole.PATIENT.value).scalar_subquery()
    )
    active_patients = await db.scalar(stmt) or 0

    stmt = select(func.count(User.id)).where(
        User.is_deleted == False,
        User.role_id.in_([
            select(Role.id).where(Role.name == UserRole.DOCTOR.value).scalar_subquery(),
            select(Role.id).where(Role.name == UserRole.NURSE.value).scalar_subquery(),
        ])
    )
    staff_members = await db.scalar(stmt) or 0

    # Today's appointments
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start.replace(hour=23, minute=59, second=59)
    stmt = select(func.count(Appointment.id)).where(
        Appointment.scheduled_at >= today_start,
        Appointment.scheduled_at <= today_end
    )
    appointments_today = await db.scalar(stmt) or 0

    # Appointment stats
    stmt = select(func.count(Appointment.id)).where(Appointment.status == "scheduled")
    appointments_scheduled = await db.scalar(stmt) or 0

    stmt = select(func.count(Appointment.id)).where(Appointment.status == "completed")
    appointments_completed = await db.scalar(stmt) or 0

    stmt = select(func.count(Appointment.id)).where(Appointment.status == "cancelled")
    appointments_cancelled = await db.scalar(stmt) or 0

    stmt = select(func.count(Appointment.id)).where(Appointment.status == "no_show")
    appointments_no_show = await db.scalar(stmt) or 0

    stats = AdminStats(
        total_users=total_users,
        active_patients=active_patients,
        staff_members=staff_members,
        appointments_today=appointments_today,
        appointments_scheduled=appointments_scheduled,
        appointments_completed=appointments_completed,
        appointments_cancelled=appointments_cancelled,
        appointments_no_show=appointments_no_show,
    )

    return AdminDashboardResponse(stats=stats)


@router.get("/users", response_model=List)
async def list_admin_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    role: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all users (admin only)."""
    query = select(User).where(User.is_deleted == False)

    if search:
        query = query.where(
            or_(
                User.email.ilike(f"%{search}%"),
                User.username.ilike(f"%{search}%"),
                User.full_name.ilike(f"%{search}%"),
            )
        )

    if role:
        query = query.join(Role).where(Role.name == role)

    if status:
        query = query.where(User.status == status)

    query = query.order_by(User.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    users = result.scalars().all()

    return users


@router.get("/doctors", response_model=List)
async def list_admin_doctors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    status: Optional[str] = None,
    department: Optional[str] = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all doctors (admin only)."""
    query = select(DoctorProfile).options(
        selectinload(DoctorProfile.user)
    )

    if search:
        query = query.join(User).where(
            or_(
                User.full_name.ilike(f"%{search}%"),
                DoctorProfile.employee_id.ilike(f"%{search}%"),
                DoctorProfile.license_number.ilike(f"%{search}%"),
            )
        )

    if status == "active":
        query = query.where(DoctorProfile.is_active == True, DoctorProfile.on_leave == False)
    elif status == "on_leave":
        query = query.where(DoctorProfile.on_leave == True)
    elif status == "inactive":
        query = query.where(DoctorProfile.is_active == False)

    if department:
        query = query.where(DoctorProfile.department == department)

    query = query.order_by(DoctorProfile.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    doctors = result.scalars().all()

    return doctors


@router.get("/nurses", response_model=List)
async def list_admin_nurses(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    status: Optional[str] = None,
    department: Optional[str] = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all nurses (admin only)."""
    query = select(NurseProfile).options(
        selectinload(NurseProfile.user)
    )

    if search:
        query = query.join(User).where(
            or_(
                User.full_name.ilike(f"%{search}%"),
                NurseProfile.employee_id.ilike(f"%{search}%"),
                NurseProfile.license_number.ilike(f"%{search}%"),
            )
        )

    if status == "active":
        query = query.where(NurseProfile.is_active == True, NurseProfile.on_leave == False)
    elif status == "on_leave":
        query = query.where(NurseProfile.on_leave == True)
    elif status == "inactive":
        query = query.where(NurseProfile.is_active == False)

    if department:
        query = query.where(NurseProfile.department == department)

    query = query.order_by(NurseProfile.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    nurses = result.scalars().all()

    return nurses


@router.get("/departments")
async def list_departments(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get list of all departments."""
    # Get unique departments from doctors and nurses
    doctor_depts = select(DoctorProfile.department).where(DoctorProfile.department.is_not(None))
    nurse_depts = select(NurseProfile.department).where(NurseProfile.department.is_not(None))

    result = await db.execute(doctor_depts.union(nurse_depts))
    departments = [row[0] for row in result.all() if row[0]]

    return sorted(list(set(departments)))


@router.get("/appointments", response_model=List)
async def list_admin_appointments(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    status: Optional[str] = None,
    date_range: Optional[str] = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all appointments (admin only)."""
    query = select(Appointment).options(
        selectinload(Appointment.patient).selectinload(PatientProfile.user),
        selectinload(Appointment.doctor).selectinload(DoctorProfile.user),
    )

    if search:
        query = query.join(PatientProfile).join(User).where(
            or_(
                User.full_name.ilike(f"%{search}%"),
                Appointment.appointment_number.ilike(f"%{search}%"),
            )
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

    query = query.order_by(Appointment.scheduled_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    appointments = result.scalars().all()

    # Add stats
    total = await db.scalar(select(func.count(Appointment.id)))
    scheduled = await db.scalar(select(func.count(Appointment.id)).where(Appointment.status == "scheduled"))
    completed = await db.scalar(select(func.count(Appointment.id)).where(Appointment.status == "completed"))
    cancelled = await db.scalar(select(func.count(Appointment.id)).where(Appointment.status == "cancelled"))
    no_show = await db.scalar(select(func.count(Appointment.id)).where(Appointment.status == "no_show"))

    return {
        "items": appointments,
        "stats": {
            "total": total or 0,
            "scheduled": scheduled or 0,
            "completed": completed or 0,
            "cancelled": cancelled or 0,
            "no_show": no_show or 0,
        }
    }


@router.get("/audit-logs", response_model=List)
async def list_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    search: Optional[str] = None,
    action: Optional[str] = None,
    resource_type: Optional[str] = None,
    success: Optional[bool] = None,
    date_range: Optional[str] = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List audit logs (admin only)."""
    query = select(AuditLog).options(selectinload(AuditLog.user))

    if search:
        query = query.where(
            or_(
                AuditLog.action.ilike(f"%{search}%"),
                AuditLog.resource_type.ilike(f"%{search}%"),
                AuditLog.resource_id.ilike(f"%{search}%"),
                AuditLog.description.ilike(f"%{search}%"),
            )
        )

    if action:
        query = query.where(AuditLog.action == action)

    if resource_type:
        query = query.where(AuditLog.resource_type == resource_type)

    if success is not None:
        query = query.where(AuditLog.success == success)

    if date_range:
        now = datetime.now(timezone.utc)
        if date_range == "today":
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            query = query.where(AuditLog.created_at >= start)
        elif date_range == "week":
            start = now - __import__('datetime').timedelta(days=7)
            query = query.where(AuditLog.created_at >= start)
        elif date_range == "month":
            start = now - __import__('datetime').timedelta(days=30)
            query = query.where(AuditLog.created_at >= start)

    query = query.order_by(AuditLog.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    logs = result.scalars().all()

    return logs


from app.models import Role, PatientProfile