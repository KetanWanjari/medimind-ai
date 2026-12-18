"""Users API routes."""
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.middleware.auth import get_current_user, require_admin, require_staff
from app.models import User, Role, UserRole, UserStatus
from app.schemas.user import UserResponse, UserListResponse, UserCreate, UserUpdate, RoleResponse, RoleCreate, RoleUpdate
from app.core.security import get_password_hash

router = APIRouter()


@router.get("", response_model=UserListResponse)
async def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    role: Optional[UserRole] = None,
    status: Optional[UserStatus] = None,
    search: Optional[str] = None,
    email_verified: Optional[bool] = None,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all users with pagination and filters (admin only)."""
    query = select(User).where(User.is_deleted == False).options(selectinload(User.role))

    if role:
        query = query.join(Role).where(Role.name == role.value)
    if status:
        query = query.where(User.status == status)
    if search:
        query = query.where(
            or_(
                User.email.ilike(f"%{search}%"),
                User.username.ilike(f"%{search}%"),
                User.full_name.ilike(f"%{search}%"),
            )
        )
    if email_verified is not None:
        query = query.where(User.email_verified == email_verified)

    # Get total count
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Apply pagination
    query = query.offset((page - 1) * page_size).limit(page_size).order_by(User.created_at.desc())

    result = await db.execute(query)
    users = result.scalars().all()

    # Build response
    user_responses = []
    for user in users:
        user_responses.append(UserResponse(
            id=user.id,
            email=user.email,
            username=user.username,
            full_name=user.full_name,
            phone=user.phone,
            date_of_birth=user.date_of_birth,
            gender=user.gender,
            address=user.address,
            emergency_contact=user.emergency_contact,
            emergency_phone=user.emergency_phone,
            role_id=user.role_id,
            role_name=user.role.name if user.role else None,
            status=user.status,
            email_verified=user.email_verified,
            phone_verified=user.phone_verified,
            last_login_at=user.last_login_at,
            last_login_ip=user.last_login_ip,
            failed_login_attempts=user.failed_login_attempts,
            locked_until=user.locked_until,
            two_factor_enabled=user.two_factor_enabled,
            preferences=user.preferences,
            timezone=user.timezone,
            language=user.language,
            is_deleted=user.is_deleted,
            deleted_at=user.deleted_at,
            created_at=user.created_at,
            updated_at=user.updated_at,
        ))

    total_pages = (total + page_size - 1) // page_size

    return UserListResponse(
        items=user_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
        has_next=page < total_pages,
        has_prev=page > 1,
    )


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Get user by ID (admin only)."""
    stmt = select(User).where(User.id == user_id, User.is_deleted == False).options(selectinload(User.role))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        phone=user.phone,
        date_of_birth=user.date_of_birth,
        gender=user.gender,
        address=user.address,
        emergency_contact=user.emergency_contact,
        emergency_phone=user.emergency_phone,
        role_id=user.role_id,
        role_name=user.role.name if user.role else None,
        status=user.status,
        email_verified=user.email_verified,
        phone_verified=user.phone_verified,
        last_login_at=user.last_login_at,
        last_login_ip=user.last_login_ip,
        failed_login_attempts=user.failed_login_attempts,
        locked_until=user.locked_until,
        two_factor_enabled=user.two_factor_enabled,
        preferences=user.preferences,
        timezone=user.timezone,
        language=user.language,
        is_deleted=user.is_deleted,
        deleted_at=user.deleted_at,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.post("", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    data: UserCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Create a new user (admin only)."""
    # Check if email exists
    stmt = select(User).where(User.email == data.email)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    # Check if username exists
    stmt = select(User).where(User.username == data.username)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username already taken")

    # Get role
    stmt = select(Role).where(Role.name == data.role.value)
    result = await db.execute(stmt)
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(status_code=400, detail="Invalid role")

    # Hash password
    hashed_password = get_password_hash(data.password)

    # Create user
    user = User(
        email=data.email,
        username=data.username,
        hashed_password=hashed_password,
        full_name=data.full_name,
        phone=data.phone,
        date_of_birth=data.date_of_birth,
        gender=data.gender,
        address=data.address,
        emergency_contact=data.emergency_contact,
        emergency_phone=data.emergency_phone,
        role_id=role.id,
        status=data.status,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)

    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        phone=user.phone,
        date_of_birth=user.date_of_birth,
        gender=user.gender,
        address=user.address,
        emergency_contact=user.emergency_contact,
        emergency_phone=user.emergency_phone,
        role_id=user.role_id,
        role_name=user.role.name if user.role else None,
        status=user.status,
        email_verified=user.email_verified,
        phone_verified=user.phone_verified,
        last_login_at=user.last_login_at,
        last_login_ip=user.last_login_ip,
        failed_login_attempts=user.failed_login_attempts,
        locked_until=user.locked_until,
        two_factor_enabled=user.two_factor_enabled,
        preferences=user.preferences,
        timezone=user.timezone,
        language=user.language,
        is_deleted=user.is_deleted,
        deleted_at=user.deleted_at,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.patch("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: UUID,
    data: UserUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update user (admin only)."""
    stmt = select(User).where(User.id == user_id, User.is_deleted == False).options(selectinload(User.role))
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update fields
    update_data = data.model_dump(exclude_unset=True)
    if "role_id" in update_data:
        # Verify role exists
        stmt = select(Role).where(Role.id == update_data["role_id"])
        result = await db.execute(stmt)
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Invalid role")

    for field, value in update_data.items():
        setattr(user, field, value)

    await db.commit()
    await db.refresh(user)

    return UserResponse(
        id=user.id,
        email=user.email,
        username=user.username,
        full_name=user.full_name,
        phone=user.phone,
        date_of_birth=user.date_of_birth,
        gender=user.gender,
        address=user.address,
        emergency_contact=user.emergency_contact,
        emergency_phone=user.emergency_phone,
        role_id=user.role_id,
        role_name=user.role.name if user.role else None,
        status=user.status,
        email_verified=user.email_verified,
        phone_verified=user.phone_verified,
        last_login_at=user.last_login_at,
        last_login_ip=user.last_login_ip,
        failed_login_attempts=user.failed_login_attempts,
        locked_until=user.locked_until,
        two_factor_enabled=user.two_factor_enabled,
        preferences=user.preferences,
        timezone=user.timezone,
        language=user.language,
        is_deleted=user.is_deleted,
        deleted_at=user.deleted_at,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.patch("/{user_id}/activate")
async def activate_user(
    user_id: UUID,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Activate a user (admin only)."""
    stmt = select(User).where(User.id == user_id, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.status = UserStatus.ACTIVE
    await db.commit()

    return {"message": "User activated"}


@router.patch("/{user_id}/deactivate")
async def deactivate_user(
    user_id: UUID,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Deactivate a user (admin only)."""
    stmt = select(User).where(User.id == user_id, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.status = UserStatus.INACTIVE
    await db.commit()

    return {"message": "User deactivated"}


@router.patch("/{user_id}/suspend")
async def suspend_user(
    user_id: UUID,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Suspend a user (admin only)."""
    stmt = select(User).where(User.id == user_id, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.status = UserStatus.SUSPENDED
    await db.commit()

    return {"message": "User suspended"}


@router.delete("/{user_id}")
async def delete_user(
    user_id: UUID,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Soft delete a user (admin only)."""
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")

    stmt = select(User).where(User.id == user_id, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_deleted = True
    user.deleted_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)
    await db.commit()

    return {"message": "User deleted"}


# Role management endpoints
@router.get("/roles", response_model=list[RoleResponse])
async def list_roles(
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """List all roles (admin only)."""
    stmt = select(Role).order_by(Role.name)
    result = await db.execute(stmt)
    roles = result.scalars().all()

    return [RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=role.permissions,
        is_system=role.is_system,
        created_at=role.created_at,
        updated_at=role.updated_at,
    ) for role in roles]


@router.post("/roles", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(
    data: RoleCreate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Create a new role (admin only)."""
    stmt = select(Role).where(Role.name == data.name)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Role name already exists")

    role = Role(
        name=data.name,
        description=data.description,
        permissions=data.permissions,
        is_system=data.is_system,
    )
    db.add(role)
    await db.commit()
    await db.refresh(role)

    return RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=role.permissions,
        is_system=role.is_system,
        created_at=role.created_at,
        updated_at=role.updated_at,
    )


@router.patch("/roles/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: UUID,
    data: RoleUpdate,
    current_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Update a role (admin only)."""
    stmt = select(Role).where(Role.id == role_id)
    result = await db.execute(stmt)
    role = result.scalar_one_or_none()

    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    if role.is_system:
        raise HTTPException(status_code=400, detail="Cannot modify system roles")

    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(role, field, value)

    await db.commit()
    await db.refresh(role)

    return RoleResponse(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=role.permissions,
        is_system=role.is_system,
        created_at=role.created_at,
        updated_at=role.updated_at,
    )