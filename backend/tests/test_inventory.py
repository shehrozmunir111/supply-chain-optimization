import pytest
import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.models.product import Product, ProductCategory, ProductStatus
from app.models.warehouse import Warehouse
from app.models.inventory import Inventory
from app.core.security import get_password_hash, create_access_token


def unique_email():
    return f"test-{uuid.uuid4().hex[:8]}@example.com"


def unique_username():
    return f"user-{uuid.uuid4().hex[:8]}"


def get_auth_headers(user: User) -> dict:
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
class TestInventoryEndpoints:
    async def test_list_inventory(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Inv User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.get(
            "/api/v1/inventory",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_get_inventory_by_product_warehouse(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Inv Get User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        
        product = Product(
            sku=f"INV-{uuid.uuid4().hex[:6].upper()}",
            name="Inventory Test Product",
            category=ProductCategory.FINISHED_GOOD,
            status=ProductStatus.ACTIVE
        )
        db_session.add(product)
        
        warehouse = Warehouse(
            name="Inv Warehouse",
            code=f"INV-{uuid.uuid4().hex[:6].upper()}",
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
        await db_session.refresh(product)
        await db_session.refresh(warehouse)
        
        inventory = Inventory(
            product_id=product.id,
            warehouse_id=warehouse.id,
            quantity_on_hand=100,
            quantity_reserved=10,
            quantity_available=90,
            reorder_point=20,
            reorder_quantity=50
        )
        db_session.add(inventory)
        await db_session.commit()
        
        response = await client.get(
            f"/api/v1/inventory/{product.id}/{warehouse.id}",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["product_id"] == product.id
        assert data["warehouse_id"] == warehouse.id
    
    async def test_update_inventory(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Inv Update User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        product = Product(
            sku=f"UPD-{uuid.uuid4().hex[:6].upper()}",
            name="Update Test Product",
            category=ProductCategory.FINISHED_GOOD,
            status=ProductStatus.ACTIVE
        )
        db_session.add(product)
        
        warehouse = Warehouse(
            name="Update Warehouse",
            code=f"UWH-{uuid.uuid4().hex[:6].upper()}",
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
        await db_session.refresh(product)
        await db_session.refresh(warehouse)
        
        inventory = Inventory(
            product_id=product.id,
            warehouse_id=warehouse.id,
            quantity_on_hand=50,
            quantity_reserved=0,
            quantity_available=50,
            reorder_point=10,
            reorder_quantity=25
        )
        db_session.add(inventory)
        await db_session.commit()
        
        response = await client.put(
            f"/api/v1/inventory/{product.id}/{warehouse.id}",
            headers=get_auth_headers(user),
            json={"quantity_on_hand": 200, "quantity_reserved": 50}
        )
        
        assert response.status_code == 200
    
    async def test_low_stock_alerts(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Low Stock User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.get(
            "/api/v1/inventory/low-stock",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
