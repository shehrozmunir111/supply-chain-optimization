import pytest
import uuid
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User, UserRole
from app.models.product import Product, ProductCategory, ProductStatus
from app.core.security import get_password_hash, create_access_token


def unique_email():
    return f"test-{uuid.uuid4().hex[:8]}@example.com"


def unique_username():
    return f"user-{uuid.uuid4().hex[:8]}"


def get_auth_headers(user: User) -> dict:
    token = create_access_token({"sub": str(user.id), "role": user.role.value})
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
class TestProductEndpoints:
    async def test_list_products(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Products User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.get(
            "/api/v1/products",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert "total" in data
    
    async def test_create_product(self, client: AsyncClient, db_session: AsyncSession, test_product_data: dict):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Create User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        response = await client.post(
            "/api/v1/products",
            headers=get_auth_headers(user),
            json=test_product_data
        )
        
        assert response.status_code == 201
        data = response.json()
        assert data["sku"] == test_product_data["sku"]
        assert data["name"] == test_product_data["name"]
    
    async def test_create_duplicate_sku(self, client: AsyncClient, db_session: AsyncSession, test_product_data: dict):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Dup User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        product = Product(
            sku=test_product_data["sku"],
            name="Existing Product",
            category=ProductCategory.FINISHED_GOOD,
            status=ProductStatus.ACTIVE
        )
        db_session.add(product)
        await db_session.commit()
        
        response = await client.post(
            "/api/v1/products",
            headers=get_auth_headers(user),
            json=test_product_data
        )
        
        assert response.status_code == 409
    
    async def test_get_product(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Get User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        product = Product(
            sku=f"GET-{uuid.uuid4().hex[:6].upper()}",
            name="Get Test Product",
            category=ProductCategory.FINISHED_GOOD,
            status=ProductStatus.ACTIVE,
            standard_price=50.0
        )
        db_session.add(product)
        await db_session.commit()
        await db_session.refresh(product)
        
        response = await client.get(
            f"/api/v1/products/{product.id}",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Get Test Product"
    
    async def test_update_product(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Update User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        product = Product(
            sku=f"UPD-{uuid.uuid4().hex[:6].upper()}",
            name="Original Name",
            category=ProductCategory.FINISHED_GOOD,
            status=ProductStatus.ACTIVE,
            standard_price=50.0
        )
        db_session.add(product)
        await db_session.commit()
        await db_session.refresh(product)
        
        response = await client.put(
            f"/api/v1/products/{product.id}",
            headers=get_auth_headers(user),
            json={"name": "Updated Name", "standard_price": 75.0}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "Updated Name"
        assert data["standard_price"] == 75.0
    
    async def test_delete_product(self, client: AsyncClient, db_session: AsyncSession):
        user = User(
            email=unique_email(),
            username=unique_username(),
            hashed_password=get_password_hash("password123"),
            full_name="Delete User",
            role=UserRole.VIEWER,
            is_active=True
        )
        db_session.add(user)
        await db_session.commit()
        await db_session.refresh(user)
        
        product = Product(
            sku=f"DEL-{uuid.uuid4().hex[:6].upper()}",
            name="To Be Deleted",
            category=ProductCategory.FINISHED_GOOD,
            status=ProductStatus.ACTIVE
        )
        db_session.add(product)
        await db_session.commit()
        await db_session.refresh(product)
        
        response = await client.delete(
            f"/api/v1/products/{product.id}",
            headers=get_auth_headers(user)
        )
        
        assert response.status_code == 204
