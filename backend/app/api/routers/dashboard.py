from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.inventory import Inventory
from app.models.order import Order, OrderStatus
from app.models.product import Product
from app.models.warehouse import Warehouse
from app.schemas.inventory import LowStockAlert

router = APIRouter()


class KPISummary(BaseModel):
    low_stock_alerts: int
    pending_orders: int
    priority_actions: int
    total_inventory_value: float


class PendingAction(BaseModel):
    id: int
    type: str
    description: str
    priority: int
    created_at: str


@router.get("/kpis", response_model=KPISummary)
async def get_kpis(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    low_stock_result = await db.execute(
        select(func.count(Inventory.id)).where(
            Inventory.quantity_on_hand <= Inventory.reorder_point
        )
    )
    low_stock_alerts = low_stock_result.scalar() or 0

    pending_orders_result = await db.execute(
        select(func.count(Order.id)).where(
            Order.status.in_([OrderStatus.PENDING, OrderStatus.CONFIRMED])
        )
    )
    pending_orders = pending_orders_result.scalar() or 0

    inventory_value_result = await db.execute(
        select(func.sum(Product.standard_cost * Inventory.quantity_on_hand))
        .select_from(Inventory)
        .join(Product, Inventory.product_id == Product.id)
        .where(Inventory.quantity_on_hand > 0)
    )
    total_inventory_value = inventory_value_result.scalar() or 0.0

    return KPISummary(
        low_stock_alerts=low_stock_alerts,
        pending_orders=pending_orders,
        priority_actions=low_stock_alerts + pending_orders,
        total_inventory_value=float(total_inventory_value),
    )


@router.get("/alerts", response_model=list[LowStockAlert])
async def get_alerts(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Inventory).options(
            selectinload(Inventory.product),
            selectinload(Inventory.warehouse)
        ).where(
            Inventory.quantity_on_hand <= Inventory.reorder_point
        ).limit(20)
    )
    inventory_items = result.scalars().all()

    alerts = []
    for inv in inventory_items:
        days_until_stockout = 0
        if inv.average_daily_usage and inv.average_daily_usage > 0:
            days_until_stockout = int(inv.quantity_on_hand / inv.average_daily_usage)

        alert_type = "warning" if inv.quantity_on_hand > (inv.safety_stock or 0) else "critical"

        product = inv.product
        warehouse = inv.warehouse

        alerts.append(
            LowStockAlert(
                id=int(inv.id),
                product_id=int(inv.product_id),
                warehouse_id=int(inv.warehouse_id),
                product_name=product.name if product else "Unknown",
                product_sku=product.sku if product else "N/A",
                warehouse_code=warehouse.code if warehouse else "N/A",
                current_quantity=int(inv.quantity_on_hand),
                reorder_point=int(inv.reorder_point),
                days_until_stockout=days_until_stockout,
                alert_type=alert_type,
            )
        )

    return alerts


@router.get("/pending-actions", response_model=list[PendingAction])
async def get_pending_actions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Inventory).where(
            Inventory.quantity_on_hand <= Inventory.reorder_point
        ).limit(10)
    )
    inventory_items = result.scalars().all()

    actions = []
    for inv in inventory_items:
        actions.append(
            PendingAction(
                id=int(inv.id),
                type="reorder",
                description=f"Low stock alert for inventory {inv.id}",
                priority=90 if inv.quantity_on_hand <= (inv.safety_stock or 0) else 70,
                created_at=str(inv.updated_at or inv.created_at),
            )
        )

    return actions
