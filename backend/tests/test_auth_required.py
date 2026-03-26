import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
class TestAuthenticationRequired:
    async def test_products_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/products")
        assert response.status_code in [401, 403]
    
    async def test_warehouses_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/warehouses")
        assert response.status_code in [401, 403]
    
    async def test_inventory_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/inventory")
        assert response.status_code in [401, 403]
    
    async def test_orders_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/orders")
        assert response.status_code in [401, 403]
    
    async def test_dashboard_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/dashboard/kpis")
        assert response.status_code in [401, 403]
    
    async def test_forecasting_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/forecasting/history")
        assert response.status_code in [401, 403]
    
    async def test_optimization_requires_auth(self, client: AsyncClient):
        response = await client.get("/api/v1/optimization/results")
        assert response.status_code in [401, 403]
    
    async def test_invalid_token(self, client: AsyncClient):
        response = await client.get(
            "/api/v1/products",
            headers={"Authorization": "Bearer invalid_token_here"}
        )
        assert response.status_code in [401, 403]
