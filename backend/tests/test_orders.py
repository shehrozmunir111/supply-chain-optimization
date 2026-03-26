import pytest
import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.models.product import Product, ProductCategory, ProductStatus
from app.models.warehouse import Warehouse
from app.models.order import Order, OrderItem, OrderType, OrderStatus
from app.core.security import get_password_hash, create_access_token


def unique_email():
    return f"test-{uuid.uuid4().hex[:8]}@example.com"


def unique_username():
    return f"user-{uuid.uuid4().hex[:8]}"


def get_auth_headers(user: User) -> dict:
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
class TestOrderEndpoints:
    async def test_list_orders(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Order User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.get(
            "/api/v1/orders",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    async def test_create_order(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Create Order User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        
        warehouse = Warehouse(
            name="Order WH",
            code=f"OWH-{uuid.uuid4().hex[:6].upper()}",
            address_line1="123 Test St",
            city="Test City",
            state="TS",
            country="US",
            postal_code="12345",
            is_active=True,
            capacity_cubic_meters=10000
        )
        db_session.add(warehouse)
        
        product = Product(
            sku=f"ORD-{uuid.uuid4().hex[:6].upper()}",
            name="Order Product",
            category=ProductCategory.FINISHED_GOOD,
            status=ProductStatus.ACTIVE
        )
        db_session.add(product)
        await db_session.commit()
        await db_session.refresh(user)
        await db_session.refresh(warehouse)
        await db_session.refresh(product)
        
        order_data = {
            "order_type": "PURCHASE",
            "target_warehouse_id": warehouse.id,
            "expected_date": "2026-04-15T10:00:00Z",
            "notes": "Test order",
            "items": [
                {
                    "product_id": product.id,
                    "quantity": 10,
                    "unit_price": 25.0
                }
            ]
        }
        
        response = await client.post(
            "/api/v1/orders",
            headers=get_auth_headers(user),
            json=order_data
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["order_type"] == "PURCHASE"
    
    async def test_get_order(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Get Order User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        
        warehouse = Warehouse(
            name="Get Order WH",
            code=f"GWH-{uuid.uuid4().hex[:6].upper()}",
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
        await db_session.refresh(user)
        await db_session.refresh(warehouse)
        
        order = Order(
            order_type=OrderType.PURCHASE,
            target_warehouse_id=warehouse.id,
            created_by=user.id,
            status=OrderStatus.PENDING
        )
        db_session.add(order)
        await db_session.commit()
        await db_session.refresh(order)
        
        response = await client.get(
            f"/api/v1/orders/{order.id}",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == order.id
    
    async def test_update_order(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Update Order User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        
        warehouse = Warehouse(
            name="Update Order WH",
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
        await db_session.refresh(user)
        await db_session.refresh(warehouse)
        
        order = Order(
            order_type=OrderType.PURCHASE,
            target_warehouse_id=warehouse.id,
            created_by=user.id,
            status=OrderStatus.PENDING,
            notes="Original notes"
        )
        db_session.add(order)
        await db_session.commit()
        await db_session.refresh(order)
        
        response = await client.put(
            f"/api/v1/orders/{order.id}",
            headers=get_auth_headers(user),
            json={"notes": "Updated notes"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["notes"] == "Updated notes"
