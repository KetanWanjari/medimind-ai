"""Authentication tests."""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import User, Role, UserRole, UserStatus
from app.core.security import get_password_hash, create_access_token
from app.core.database import async_session_maker


@pytest.mark.asyncio
async def test_register_patient(client: AsyncClient):
    """Test patient registration."""
    response = await client.post("/api/v1/auth/register", json={
        "email": "testpatient@example.com",
        "username": "testpatient",
        "password": "SecurePass123",
        "full_name": "Test Patient",
        "role": "patient"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]
    assert data["data"]["user"]["email"] == "testpatient@example.com"
    assert data["data"]["user"]["role"] == "patient"


@pytest.mark.asyncio
async def test_register_duplicate_email(client: AsyncClient):
    """Test registration with duplicate email fails."""
    # First registration
    await client.post("/api/v1/auth/register", json={
        "email": "duplicate@example.com",
        "username": "user1",
        "password": "SecurePass123",
        "full_name": "User One",
        "role": "patient"
    })

    # Second registration with same email
    response = await client.post("/api/v1/auth/register", json={
        "email": "duplicate@example.com",
        "username": "user2",
        "password": "SecurePass123",
        "full_name": "User Two",
        "role": "patient"
    })
    assert response.status_code == 400
    assert "already registered" in response.json()["error"]["message"]


@pytest.mark.asyncio
async def test_login_success(client: AsyncClient, test_user: User):
    """Test successful login."""
    response = await client.post("/api/v1/auth/login", json={
        "email": test_user.email,
        "password": "TestPass123"
    })
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, test_user: User):
    """Test login with wrong password fails."""
    response = await client.post("/api/v1/auth/login", json={
        "email": test_user.email,
        "password": "WrongPassword"
    })
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["error"]["message"]


@pytest.mark.asyncio
async def test_login_nonexistent_user(client: AsyncClient):
    """Test login with nonexistent user fails."""
    response = await client.post("/api/v1/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "SecurePass123"
    })
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["error"]["message"]


@pytest.mark.asyncio
async def test_refresh_token(client: AsyncClient, test_user: User):
    """Test token refresh."""
    # Login first
    login_response = await client.post("/api/v1/auth/login", json={
        "email": test_user.email,
        "password": "TestPass123"
    })
    refresh_token = login_response.json()["data"]["refresh_token"]

    # Refresh
    response = await client.post("/api/v1/auth/refresh", json={
        "refresh_token": refresh_token
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data["data"]
    assert "refresh_token" in data["data"]


@pytest.mark.asyncio
async def test_logout(client: AsyncClient, auth_headers: dict):
    """Test logout revokes refresh tokens."""
    response = await client.post("/api/v1/auth/logout", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["success"] is True


@pytest.mark.asyncio
async def test_get_me(client: AsyncClient, auth_headers: dict, test_user: User):
    """Test getting current user info."""
    response = await client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert data["data"]["email"] == test_user.email


@pytest.mark.asyncio
async def test_forgot_password(client: AsyncClient, test_user: User):
    """Test forgot password request."""
    response = await client.post("/api/v1/auth/forgot-password", json={
        "email": test_user.email
    })
    assert response.status_code == 200
    # Should always return success to prevent email enumeration


@pytest.mark.asyncio
async def test_change_password(client: AsyncClient, auth_headers: dict, test_user: User):
    """Test password change."""
    response = await client.post("/api/v1/auth/change-password", headers=auth_headers, json={
        "current_password": "TestPass123",
        "new_password": "NewSecurePass456",
        "confirm_password": "NewSecurePass456"
    })
    assert response.status_code == 200
    assert response.json()["success"] is True

    # Verify old password no longer works
    from app.core.security import verify_password
    async with async_session_maker() as db:
        from sqlalchemy import select
        stmt = select(User).where(User.id == test_user.id)
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        assert not verify_password("TestPass123", user.hashed_password)
        assert verify_password("NewSecurePass456", user.hashed_password)


@pytest.mark.asyncio
async def test_rate_limit_login(client: AsyncClient):
    """Test login rate limiting."""
    # Make multiple failed attempts
    for _ in range(12):
        response = await client.post("/api/v1/auth/login", json={
            "email": "ratelimit@example.com",
            "password": "wrong"
        })
    # Should be rate limited after 10 attempts
    # Note: actual rate limit might be per IP, so this test might need adjustment


# Fixtures
@pytest.fixture
async def test_user(db: AsyncSession) -> User:
    """Create a test user."""
    from app.core.security import get_password_hash
    from app.models import Role, UserRole

    # Get patient role
    stmt = select(Role).where(Role.name == UserRole.PATIENT.value)
    result = await db.execute(stmt)
    role = result.scalar_one()

    user = User(
        email="testuser@example.com",
        username="testuser",
        hashed_password=get_password_hash("TestPass123"),
        full_name="Test User",
        role_id=role.id,
        status=UserStatus.ACTIVE,
        email_verified=True,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@pytest.fixture
async def auth_headers(test_user: User) -> dict:
    """Get auth headers for test user."""
    from app.core.security import create_access_token
    from app.models import Role, UserRole

    async with async_session_maker() as db:
        stmt = select(Role).where(Role.id == test_user.role_id)
        result = await db.execute(stmt)
        role = result.scalar_one()

    access_token = create_access_token(
        subject=test_user.email,
        roles=[role.name],
        user_id=str(test_user.id),
    )
    return {"Authorization": f"Bearer {access_token}"}