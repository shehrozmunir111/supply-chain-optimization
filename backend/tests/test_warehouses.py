import pytest
import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.models.warehouse import Warehouse
from app.core.security import get_password_hash, create_access_token


def unique_email():
    return f"test-{uuid.uuid4().hex[:8]}@example.com"


def unique_username():
    return f"user-{uuid.uuid4().hex[:8]}"


def get_auth_headers(user: User) -> dict:
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
class TestWarehouseEndpoints:
    async def test_list_warehouses(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="WH User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.get(
            "/api/v1/warehouses",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_create_warehouse(self, client: AsyncClient, db_session: AsyncSession, test_warehouse_data: dict):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="WH Create User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.post(
            "/api/v1/warehouses",
            headers=get_auth_headers(user),
            json=test_warehouse_data
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == test_warehouse_data["name"]
        assert data["code"] == test_warehouse_data["code"]
    
    async def test_get_warehouse(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="WH Get User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        warehouse = Warehouse(
            name="Test Warehouse",
            code=f"WH-{uuid.uuid4().hex[:6].upper()}",
            address_line1="123 Test St",
            city="Test City",
            state="TS",
            country="US",
            postal_code="12345",
            is_active=True,
            capacity_cubic_meters=10000
        )
        db_session.add(warehouse)
        await db_session.commit()
        await db_session.refresh(warehouse)
        
        response = await client.get(
            f"/api/v1/warehouses/{warehouse.id}",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Test Warehouse"
    
    async def test_update_warehouse(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="WH Update User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        warehouse = Warehouse(
            name="Original Warehouse",
            code=f"WH-{uuid.uuid4().hex[:6].upper()}",
            address_line1="123 Test St",
            city="Test City",
            state="TS",
            country="US",
            postal_code="12345",
            is_active=True,
            capacity_cubic_meters=5000
        )
        db_session.add(warehouse)
        await db_session.commit()
        await db_session.refresh(warehouse)
        
        response = await client.put(
            f"/api/v1/warehouses/{warehouse.id}",
            headers=get_auth_headers(user),
            json={"name": "Updated Warehouse", "capacity_cubic_meters": 15000}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Warehouse"
        assert data["capacity_cubic_meters"] == 15000
