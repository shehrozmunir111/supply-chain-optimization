import pytest
import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.core.security import get_password_hash, create_access_token, create_refresh_token


def unique_email():
    return f"test-{uuid.uuid4().hex[:8]}@example.com"


def unique_username():
    return f"user-{uuid.uuid4().hex[:8]}"


@pytest.mark.asyncio
class TestAuthEndpoints:
    async def test_login_success(self, client: AsyncClient, db_session: AsyncSession, test_user_data: dict):
        email = unique_email()
        user = User(
            email=email,
            username=unique_username(),
            hashed_password=get_password_hash(test_user_data["password"]),
            full_name=test_user_data["full_name"],
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        
        response = await client.post("/api/v1/auth/login", json={
            "email": email,
            "password": test_user_data["password"]
        })
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["token_type"] == "bearer"
    
    async def test_login_invalid_credentials(self, client: AsyncClient):
        response = await client.post("/api/v1/auth/login", json={
            "email": "nonexistent@example.com",
            "password": "wrongpassword"
        })
        
        assert response.status_code == 401
    
    async def test_login_inactive_user(self, client: AsyncClient, db_session: AsyncSession, test_user_data: dict):
        email = unique_email()
        user = User(
            email=email,
            username=unique_username(),
            hashed_password=get_password_hash(test_user_data["password"]),
            full_name=test_user_data["full_name"],
            role=UserRole.VIEWER,
            is_active=False
        )
        db_session.add(user)
        await db_session.commit()
        
        response = await client.post("/api/v1/auth/login", json={
            "email": email,
            "password": test_user_data["password"]
        })
        
        assert response.status_code == 403
    
    async def test_get_current_user(self, client: AsyncClient, db_session: AsyncSession):
        email = unique_email()
        user = User(
            email=email,
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Me User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        token = create_access_token({"sub": str(user.id), "role": user.role.value})
        
        response = await client.get(
            "/api/v1/auth/me",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["email"] == email
    
    async def test_logout(self, client: AsyncClient, db_session: AsyncSession):
        email = unique_email()
        user = User(
            email=email,
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Logout User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        token = create_access_token({"sub": str(user.id), "role": user.role.value})
        
        response = await client.post(
            "/api/v1/auth/logout",
            headers={"Authorization": f"Bearer {token}"}
        )
        
        assert response.status_code == 200
        assert response.json()["message"] == "Successfully logged out"
    
    async def test_refresh_token(self, client: AsyncClient, db_session: AsyncSession):
        email = unique_email()
        user = User(
            email=email,
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Refresh User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        refresh_token = create_refresh_token({"sub": str(user.id), "role": user.role.value})
        
        response = await client.post(
            "/api/v1/auth/refresh",
            json={"refresh_token": refresh_token}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "access_token" in data
