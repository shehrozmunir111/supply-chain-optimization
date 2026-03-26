import pytest
import pytest_asyncio
import uuid
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.main import app
from app.models.database import get_db

TEST_DATABASE_URL = "postgresql+asyncpg://postgres:admin@localhost:5432/SupplyChainOptimization_db"


@pytest_asyncio.fixture(scope="function")
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool,
        pool_pre_ping=False,
    )
    
    async_session_maker = async_sessionmaker(
        engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    
    async with async_session_maker() as session:
        yield session


@pytest_asyncio.fixture(scope="function")
async def client(db_session: AsyncSession) -> AsyncGenerator[AsyncClient, None]:
    async def override_get_db():
        yield db_session
    
    app.dependency_overrides[get_db] = override_get_db
    
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac
    
    app.dependency_overrides.clear()


@pytest.fixture
def test_user_data():
    return {"email": "test@example.com", "password": "testpassword123", "full_name": "Test User"}


@pytest.fixture
def test_product_data():
    return {
        "sku": f"TEST-{uuid.uuid4().hex[:6].upper()}",
        "name": "Test Product",
        "description": "A test product",
        "category": "FINISHED_GOOD",
        "status": "ACTIVE",
        "unit_of_measure": "EA",
        "weight_kg": 1.5,
        "dimensions_cm": "10x10x10",
        "standard_cost": 10.0,
        "standard_price": 25.0,
        "lead_time_days": 7,
        "min_order_quantity": 10,
        "safety_stock_days": 3,
        "is_tracked": True,
        "is_perishable": False,
        "custom_metadata": {},
        "tags": []
    }


@pytest.fixture
def test_warehouse_data():
    return {
        "name": "Test Warehouse",
        "code": f"WH-{uuid.uuid4().hex[:6].upper()}",
        "address_line1": "123 Test St",
        "city": "Test City",
        "state": "TS",
        "country": "US",
        "postal_code": "12345",
        "latitude": 40.7128,
        "longitude": -74.0060,
        "is_active": True,
        "capacity_cubic_meters": 10000.0,
        "warehouse_type": "LOCAL_WAREHOUSE"
    }


@pytest.fixture
def test_order_data():
    return {
        "order_number": f"ORD-{uuid.uuid4().hex[:6].upper()}",
        "order_type": "PURCHASE",
        "status": "PENDING",
        "supplier_id": None,
        "customer_id": None,
        "requested_delivery_date": "2026-04-15",
        "notes": "Test order"
    }


@pytest.fixture
def test_inventory_data():
    return {
        "product_id": None,
        "warehouse_id": None,
        "quantity_on_hand": 100,
        "quantity_reserved": 0,
        "quantity_available": 100,
        "reorder_point": 20,
        "reorder_quantity": 50,
        "last_replenishment_date": "2026-03-01"
    }
