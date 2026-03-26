import pytest
import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.core.security import get_password_hash, create_access_token


def unique_email():
    return f"test-{uuid.uuid4().hex[:8]}@example.com"


def unique_username():
    return f"user-{uuid.uuid4().hex[:8]}"


def get_auth_headers(user: User) -> dict:
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
class TestDashboardEndpoints:
    async def test_get_kpis(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Dashboard User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.get(
            "/api/v1/dashboard/kpis",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "low_stock_alerts" in data
        assert "pending_orders" in data
    
    async def test_get_alerts(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Alerts User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.get(
            "/api/v1/dashboard/alerts",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_get_pending_actions(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Actions User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.get(
            "/api/v1/dashboard/pending-actions",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
