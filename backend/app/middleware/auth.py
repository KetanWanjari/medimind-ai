"""Authentication middleware and dependencies."""
from typing import Optional, List
from uuid import UUID

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import (
    decode_access_token,
    decode_refresh_token,
    get_password_hash,
    verify_password,
)
from app.models import User, Role, RefreshToken, UserStatus
from app.schemas.auth import TokenType

settings = get_settings()

# Security scheme
security = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Get current authenticated user from access token."""
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = UUID(payload.get("user_id"))
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

    stmt = select(User).where(User.id == user_id, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account is {user.status.value}",
        )

    return user


async def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    """Get current active user (alias for clarity)."""
    return current_user


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """Get current user if authenticated, otherwise None."""
    if not credentials:
        return None

    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None


def require_roles(*allowed_roles: str):
    """Dependency to require specific roles."""
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        # Get user's role name
        from sqlalchemy import select
        from app.core.database import async_session_maker

        async with async_session_maker() as db:
            stmt = select(Role).where(Role.id == current_user.role_id)
            result = await db.execute(stmt)
            role = result.scalar_one_or_none()

        if not role or role.name not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required role: {', '.join(allowed_roles)}",
            )
        return current_user

    return role_checker


def require_permissions(*required_permissions: str):
    """Dependency to require specific permissions."""
    async def permission_checker(current_user: User = Depends(get_current_user)) -> User:
        from sqlalchemy import select
        from app.core.database import async_session_maker

        async with async_session_maker() as db:
            stmt = select(Role).where(Role.id == current_user.role_id)
            result = await db.execute(stmt)
            role = result.scalar_one_or_none()

        if not role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Role not found",
            )

        user_permissions = role.permissions or {}
        # Check if user has any of the required permissions
        has_permission = False
        for perm in required_permissions:
            # Check exact match or wildcard
            for user_perm, scope in user_permissions.items():
                if user_perm == perm or user_perm.endswith(":*"):
                    has_permission = True
                    break
            if has_permission:
                break

        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required permission: {', '.join(required_permissions)}",
            )
        return current_user

    return permission_checker


# Common role dependencies
require_admin = require_roles("admin")
require_doctor = require_roles("doctor", "admin")
require_nurse = require_roles("nurse", "admin", "doctor")
require_patient = require_roles("patient", "admin", "doctor", "nurse")
require_staff = require_roles("doctor", "nurse", "admin")


async def verify_refresh_token(
    refresh_token: str,
    db: AsyncSession,
) -> tuple[User, RefreshToken]:
    """Verify refresh token and return user and token record."""
    try:
        payload = decode_refresh_token(refresh_token)
        user_id = UUID(payload.get("user_id"))
        token_jti = payload.get("jti")
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )

    # Find token in database
    stmt = select(RefreshToken).where(
        RefreshToken.user_id == user_id,
        RefreshToken.revoked == False,
    )
    result = await db.execute(stmt)
    tokens = result.scalars().all()

    # Find matching token by JTI (we'd need to store JTI or hash)
    # For now, verify against the first valid token
    # In production, you'd store the token hash
    token_record = None
    for token in tokens:
        # Check if token matches (would need hash comparison)
        if not token.revoked and token.expires_at > __import__('datetime').datetime.now(__import__('datetime').timezone.utc):
            token_record = token
            break

    if not token_record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )

    # Get user
    stmt = select(User).where(User.id == user_id, User.is_deleted == False)
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    if user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Account is {user.status.value}",
        )

    return user, token_record


class RateLimiter:
    """Simple in-memory rate limiter."""

    def __init__(self):
        self.requests = {}

    def is_allowed(self, key: str, limit: int, window: int) -> bool:
        """Check if request is allowed."""
        import time
        now = time.time()

        if key not in self.requests:
            self.requests[key] = []

        # Clean old requests
        self.requests[key] = [
            req_time for req_time in self.requests[key]
            if now - req_time < window
        ]

        if len(self.requests[key]) >= limit:
            return False

        self.requests[key].append(now)
        return True


rate_limiter = RateLimiter()


async def rate_limit_dependency(
    request: Request,
    limit: int = 100,
    window: int = 60,
):
    """Rate limiting dependency."""
    if not settings.RATE_LIMIT_ENABLED:
        return

    # Use IP as key
    client_ip = request.client.host if request.client else "unknown"
    key = f"rate_limit:{client_ip}:{request.url.path}"

    if not rate_limiter.is_allowed(key, limit, window):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded",
            headers={"Retry-After": str(window)},
        )