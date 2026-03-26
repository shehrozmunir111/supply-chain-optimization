from fastapi import APIRouter

from app.api.routers import (
    auth,
    products,
    warehouses,
    inventory,
    orders,
    forecasting,
    optimization,
    dashboard,
    health,
)

router = APIRouter()

router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(products.router, prefix="/products", tags=["products"])
router.include_router(warehouses.router, prefix="/warehouses", tags=["warehouses"])
router.include_router(inventory.router, prefix="/inventory", tags=["inventory"])
router.include_router(orders.router, prefix="/orders", tags=["orders"])
router.include_router(forecasting.router, prefix="/forecasting", tags=["forecasting"])
router.include_router(optimization.router, prefix="/optimization", tags=["optimization"])
router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
router.include_router(health.router, prefix="/health", tags=["health"])
