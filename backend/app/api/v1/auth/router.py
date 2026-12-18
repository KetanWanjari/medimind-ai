"""Authentication API routes."""
from datetime import timedelta
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from pydantic import EmailStr

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_access_token,
    decode_refresh_token,
    get_password_hash,
    verify_password,
)
from app.middleware.auth import (
    get_current_user,
    get_optional_user,
    verify_refresh_token,
    rate_limit_dependency,
)
from app.models import User, Role, RefreshToken, PasswordResetToken, EmailVerificationToken, AuditLog, UserStatus
from app.schemas.auth import (
    RegisterRequest,
    LoginRequest,
    RefreshTokenRequest,
    ForgotPasswordRequest,
    ResetPasswordRequest,
    VerifyEmailRequest,
    ResendVerificationRequest,
    ChangePasswordRequest,
    TokenResponse,
    UserResponse,
    AuthStatusResponse,
    MessageResponse,
)
from app.schemas.user import UserRole

settings = get_settings()

router = APIRouter(prefix="/auth", tags=["Authentication"])


async def log_audit(
    db: AsyncSession,
    user_id: Optional[UUID],
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    description: Optional[str] = None,
    request: Optional[Request] = None,
    success: bool = True,
    error_message: Optional[str] = None,
):
    """Log audit event."""
    ip_address = None
    user_agent = None
    request_id = None

    if request:
        ip_address = request.client.host if request.client else None
        user_agent = request.headers.get("user-agent")
        request_id = request.headers.get("x-request-id")

    audit_log = AuditLog(
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        description=description,
        ip_address=ip_address,
        user_agent=user_agent,
        request_id=request_id,
        success=success,
        error_message=error_message,
    )
    db.add(audit_log)
    await db.flush()


def get_client_ip(request: Request) -> str:
    """Get client IP address."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(
    request: Request,
    data: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """Register a new user."""
    # Check rate limit
    await rate_limit_dependency(request, limit=5, window=300)  # 5 requests per 5 minutes

    # Check if email already exists
    stmt = select(User).where(User.email == data.email)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        await log_audit(
            db, None, "register", "user", None,
            f"Registration attempt with existing email: {data.email}",
            request, False, "Email already registered"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Check if username already exists
    stmt = select(User).where(User.username == data.username)
    result = await db.execute(stmt)
    if result.scalar_one_or_none():
        await log_audit(
            db, None, "register", "user", None,
            f"Registration attempt with existing username: {data.username}",
            request, False, "Username already taken"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )

    # Get role
    stmt = select(Role).where(Role.name == data.role.value)
    result = await db.execute(stmt)
    role = result.scalar_one_or_none()
    if not role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role"
        )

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
        role_id=role.id,
        status=UserStatus.PENDING_VERIFICATION,
    )
    db.add(user)
    await db.flush()

    # Create tokens
    access_token = create_access_token(
        subject=user.email,
        roles=[role.name],
        user_id=str(user.id),
    )
    refresh_token = create_refresh_token(
        subject=user.email,
        user_id=str(user.id),
    )

    # Store refresh token
    refresh_token_record = RefreshToken(
        user_id=user.id,
        token_hash=get_password_hash(refresh_token),  # Store hash
        expires_at=__import__('datetime').datetime.now(__import__('datetime').timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        user_agent=request.headers.get("user-agent"),
        ip_address=get_client_ip(request),
    )
    db.add(refresh_token_record)

    # Create email verification token
    from uuid import uuid4
    verification_token = str(uuid4())
    verification_record = EmailVerificationToken(
        user_id=user.id,
        email=user.email,
        token_hash=get_password_hash(verification_token),
        expires_at=__import__('datetime').datetime.now(__import__('datetime').timezone.utc) + timedelta(hours=24),
        ip_address=get_client_ip(request),
    )
    db.add(verification_record)

    await db.commit()
    await db.refresh(user)

    # Log audit
    await log_audit(
        db, user.id, "register", "user", str(user.id),
        f"User registered with role: {data.role.value}",
        request, True
    )

    # Return response
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user),
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: Request,
    response: Response,
    data: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """User login."""
    # Check rate limit
    await rate_limit_dependency(request, limit=10, window=300)  # 10 requests per 5 minutes

    # Find user
    stmt = select(User).where(User.email == data.email, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        await log_audit(
            db, None, "login", "user", None,
            f"Login attempt for non-existent email: {data.email}",
            request, False, "Invalid credentials"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # Check if account is locked
    if user.locked_until and user.locked_until > __import__('datetime').datetime.now(__import__('datetime').timezone.utc):
        await log_audit(
            db, user.id, "login", "user", str(user.id),
            "Login attempt on locked account",
            request, False, "Account locked"
        )
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account temporarily locked due to failed attempts"
        )

    # Verify password
    if not verify_password(data.password, user.hashed_password):
        # Increment failed attempts
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= 5:
            user.locked_until = __import__('datetime').datetime.now(__import__('datetime').timezone.utc) + timedelta(minutes=15)
        await db.commit()

        await log_audit(
            db, user.id, "login", "user", str(user.id),
            "Failed login attempt - invalid password",
            request, False, "Invalid credentials"
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # Reset failed attempts on successful login
    user.failed_login_attempts = 0
    user.locked_until = None
    user.last_login_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)
    user.last_login_ip = get_client_ip(request)

    # Get role
    stmt = select(Role).where(Role.id == user.role_id)
    result = await db.execute(stmt)
    role = result.scalar_one_or_none()

    if not role:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="User role not found"
        )

    # Create tokens
    access_token = create_access_token(
        subject=user.email,
        roles=[role.name],
        user_id=str(user.id),
    )
    refresh_token = create_refresh_token(
        subject=user.email,
        user_id=str(user.id),
    )

    # Store refresh token
    refresh_token_record = RefreshToken(
        user_id=user.id,
        token_hash=get_password_hash(refresh_token),
        expires_at=__import__('datetime').datetime.now(__import__('datetime').timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        user_agent=request.headers.get("user-agent"),
        ip_address=get_client_ip(request),
    )
    db.add(refresh_token_record)

    await db.commit()
    await db.refresh(user)

    # Log audit
    await log_audit(
        db, user.id, "login", "user", str(user.id),
        "Successful login",
        request, True
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: Request,
    data: RefreshTokenRequest,
    db: AsyncSession = Depends(get_db),
):
    """Refresh access token."""
    # Verify refresh token
    user, token_record = await verify_refresh_token(data.refresh_token, db)

    # Revoke old refresh token
    token_record.revoked = True
    token_record.revoked_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)

    # Get role
    stmt = select(Role).where(Role.id == user.role_id)
    result = await db.execute(stmt)
    role = result.scalar_one_or_none()

    # Create new tokens
    access_token = create_access_token(
        subject=user.email,
        roles=[role.name] if role else [],
        user_id=str(user.id),
    )
    new_refresh_token = create_refresh_token(
        subject=user.email,
        user_id=str(user.id),
    )

    # Store new refresh token
    new_refresh_token_record = RefreshToken(
        user_id=user.id,
        token_hash=get_password_hash(new_refresh_token),
        expires_at=__import__('datetime').datetime.now(__import__('datetime').timezone.utc) + timedelta(days=settings.JWT_REFRESH_TOKEN_EXPIRE_DAYS),
        user_agent=request.headers.get("user-agent"),
        ip_address=get_client_ip(request),
        replaced_by_token_hash=get_password_hash(new_refresh_token),
    )
    db.add(new_refresh_token_record)

    # Mark old token as replaced
    token_record.replaced_by_token_hash = get_password_hash(new_refresh_token)

    await db.commit()
    await db.refresh(user)

    # Log audit
    await log_audit(
        db, user.id, "refresh_token", "user", str(user.id),
        "Access token refreshed",
        request, True
    )

    return TokenResponse(
        access_token=access_token,
        refresh_token=new_refresh_token,
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user),
    )


@router.post("/logout", response_model=MessageResponse)
async def logout(
    request: Request,
    credentials: HTTPAuthorizationCredentials = Depends(HTTPBearer(auto_error=False)),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """User logout - revoke refresh tokens."""
    # Revoke all refresh tokens for the user
    stmt = select(RefreshToken).where(
        RefreshToken.user_id == current_user.id,
        RefreshToken.revoked == False,
    )
    result = await db.execute(stmt)
    tokens = result.scalars().all()

    for token in tokens:
        token.revoked = True
        token.revoked_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)

    await db.commit()

    # Log audit
    await log_audit(
        db, current_user.id, "logout", "user", str(current_user.id),
        f"User logged out, {len(tokens)} tokens revoked",
        request, True
    )

    return MessageResponse(message="Successfully logged out")


@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(
    request: Request,
    data: ForgotPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Request password reset."""
    # Check rate limit
    await rate_limit_dependency(request, limit=3, window=3600)  # 3 requests per hour

    # Find user
    stmt = select(User).where(User.email == data.email, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    # Always return success to prevent email enumeration
    if not user:
        await log_audit(
            db, None, "forgot_password", "user", None,
            f"Password reset requested for non-existent email: {data.email}",
            request, True
        )
        return MessageResponse(message="If the email exists, a reset link has been sent")

    # Create password reset token
    from uuid import uuid4
    reset_token = str(uuid4())
    reset_record = PasswordResetToken(
        user_id=user.id,
        token_hash=get_password_hash(reset_token),
        expires_at=__import__('datetime').datetime.now(__import__('datetime').timezone.utc) + timedelta(hours=1),
        ip_address=get_client_ip(request),
    )
    db.add(reset_record)
    await db.commit()

    # Log audit
    await log_audit(
        db, user.id, "forgot_password", "user", str(user.id),
        "Password reset requested",
        request, True
    )

    # TODO: Send email with reset token
    # For now, return the token in response (development only)
    return MessageResponse(message="If the email exists, a reset link has been sent")


@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(
    request: Request,
    data: ResetPasswordRequest,
    db: AsyncSession = Depends(get_db),
):
    """Reset password with token."""
    if data.password != data.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )

    # Find valid reset token
    stmt = select(PasswordResetToken).where(
        PasswordResetToken.used == False,
        PasswordResetToken.expires_at > __import__('datetime').datetime.now(__import__('datetime').timezone.utc),
    )
    result = await db.execute(stmt)
    tokens = result.scalars().all()

    # Find matching token (compare hash)
    reset_record = None
    for token in tokens:
        if verify_password(data.token, token.token_hash):
            reset_record = token
            break

    if not reset_record:
        await log_audit(
            db, None, "reset_password", "user", None,
            "Invalid or expired reset token",
            request, False, "Invalid token"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token"
        )

    # Get user
    stmt = select(User).where(User.id == reset_record.user_id, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not found"
        )

    # Update password
    user.hashed_password = get_password_hash(data.password)
    user.failed_login_attempts = 0
    user.locked_until = None

    # Mark token as used
    reset_record.used = True
    reset_record.used_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)

    # Revoke all refresh tokens
    stmt = select(RefreshToken).where(
        RefreshToken.user_id == user.id,
        RefreshToken.revoked == False,
    )
    result = await db.execute(stmt)
    refresh_tokens = result.scalars().all()
    for token in refresh_tokens:
        token.revoked = True
        token.revoked_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)

    await db.commit()

    # Log audit
    await log_audit(
        db, user.id, "reset_password", "user", str(user.id),
        "Password reset successful",
        request, True
    )

    return MessageResponse(message="Password has been reset successfully")


@router.post("/verify-email", response_model=MessageResponse)
async def verify_email(
    request: Request,
    data: VerifyEmailRequest,
    db: AsyncSession = Depends(get_db),
):
    """Verify email with token."""
    # Find valid verification token
    stmt = select(EmailVerificationToken).where(
        EmailVerificationToken.verified == False,
        EmailVerificationToken.expires_at > __import__('datetime').datetime.now(__import__('datetime').timezone.utc),
    )
    result = await db.execute(stmt)
    tokens = result.scalars().all()

    verification_record = None
    for token in tokens:
        if verify_password(data.token, token.token_hash):
            verification_record = token
            break

    if not verification_record:
        await log_audit(
            db, None, "verify_email", "user", None,
            "Invalid or expired verification token",
            request, False, "Invalid token"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired verification token"
        )

    # Get user
    stmt = select(User).where(User.id == verification_record.user_id, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User not found"
        )

    # Verify email
    user.email_verified = True
    user.email_verified_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)
    user.status = UserStatus.ACTIVE

    # Mark token as verified
    verification_record.verified = True
    verification_record.verified_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)

    await db.commit()

    # Log audit
    await log_audit(
        db, user.id, "verify_email", "user", str(user.id),
        "Email verified successfully",
        request, True
    )

    return MessageResponse(message="Email verified successfully")


@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification(
    request: Request,
    data: ResendVerificationRequest,
    db: AsyncSession = Depends(get_db),
):
    """Resend email verification."""
    # Check rate limit
    await rate_limit_dependency(request, limit=3, window=3600)  # 3 requests per hour

    # Find user
    stmt = select(User).where(User.email == data.email, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    # Always return success to prevent email enumeration
    if not user or user.email_verified:
        return MessageResponse(message="If the email exists and is not verified, a verification link has been sent")

    # Create new verification token
    from uuid import uuid4
    verification_token = str(uuid4())
    verification_record = EmailVerificationToken(
        user_id=user.id,
        email=user.email,
        token_hash=get_password_hash(verification_token),
        expires_at=__import__('datetime').datetime.now(__import__('datetime').timezone.utc) + timedelta(hours=24),
        ip_address=get_client_ip(request),
    )
    db.add(verification_record)
    await db.commit()

    # Log audit
    await log_audit(
        db, user.id, "resend_verification", "user", str(user.id),
        "Verification email resent",
        request, True
    )

    return MessageResponse(message="If the email exists and is not verified, a verification link has been sent")


@router.post("/change-password", response_model=MessageResponse)
async def change_password(
    request: Request,
    data: ChangePasswordRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Change password for authenticated user."""
    # Verify current password
    if not verify_password(data.current_password, current_user.hashed_password):
        await log_audit(
            db, current_user.id, "change_password", "user", str(current_user.id),
            "Failed password change - invalid current password",
            request, False, "Invalid current password"
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect"
        )

    if data.new_password != data.confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )

    # Update password
    current_user.hashed_password = get_password_hash(data.new_password)

    # Revoke all refresh tokens
    stmt = select(RefreshToken).where(
        RefreshToken.user_id == current_user.id,
        RefreshToken.revoked == False,
    )
    result = await db.execute(stmt)
    refresh_tokens = result.scalars().all()
    for token in refresh_tokens:
        token.revoked = True
        token.revoked_at = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)

    await db.commit()

    # Log audit
    await log_audit(
        db, current_user.id, "change_password", "user", str(current_user.id),
        "Password changed successfully",
        request, True
    )

    return MessageResponse(message="Password changed successfully")


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    current_user: User = Depends(get_current_user),
):
    """Get current user information."""
    return UserResponse.model_validate(current_user)


@router.get("/status", response_model=AuthStatusResponse)
async def get_auth_status(
    current_user: Optional[User] = Depends(get_optional_user),
    db: AsyncSession = Depends(get_db),
):
    """Get authentication status."""
    if not current_user:
        return AuthStatusResponse(authenticated=False)

    # Get user's permissions
    stmt = select(Role).where(Role.id == current_user.role_id)
    result = await db.execute(stmt)
    role = result.scalar_one_or_none()

    permissions = []
    if role and role.permissions:
        for perm, scope in role.permissions.items():
            if scope == "all" or (isinstance(scope, list) and "all" in scope):
                permissions.append(f"{perm}:*")
            elif isinstance(scope, list):
                for s in scope:
                    permissions.append(f"{perm}:{s}")
            else:
                permissions.append(f"{perm}:{scope}")

    return AuthStatusResponse(
        authenticated=True,
        user=UserResponse.model_validate(current_user),
        permissions=permissions,
    )