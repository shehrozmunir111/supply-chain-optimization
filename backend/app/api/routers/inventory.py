from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func
from sqlalchemy.orm import selectinload
from typing import Optional, List
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.inventory import Inventory, InventoryStatus, InventoryTransaction, InventoryTransactionType
from app.models.product import Product
from app.models.warehouse import Warehouse
from app.schemas.inventory import (
    InventoryCreate,
    InventoryUpdate,
    InventoryResponse,
    InventoryWithDetailsResponse,
    LowStockAlert,
)

router = APIRouter()


class InventoryAdjustmentCreate(BaseModel):
    product_id: int
    warehouse_id: int
    adjustment_quantity: int
    adjustment_type: str
    reason: Optional[str] = None


class InventoryAdjustmentResponse(BaseModel):
    id: int
    inventory_id: int
    transaction_type: str
    quantity: int
    quantity_before: int
    quantity_after: int
    reason: Optional[str] = None
    performed_by: str
    created_at: str

    class Config:
        from_attributes = True


@router.get("", response_model=List[InventoryWithDetailsResponse])
async def list_inventory(
    warehouse_id: Optional[int] = None,
    product_id: Optional[int] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Inventory).options(
        selectinload(Inventory.product),
        selectinload(Inventory.warehouse)
    )

    filters = []
    if warehouse_id:
        query = query.where(Inventory.warehouse_id == warehouse_id)
        filters.append(Inventory.warehouse_id == warehouse_id)
    if product_id:
        query = query.where(Inventory.product_id == product_id)
        filters.append(Inventory.product_id == product_id)

    count_query = select(func.count(Inventory.id))
    if filters:
        count_query = count_query.where(and_(*filters))
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0

    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    inventory_items = result.scalars().all()

    items = []
    for inv in inventory_items:
        product = inv.product
        warehouse = inv.warehouse
        items.append(
            InventoryWithDetailsResponse(
                id=int(inv.id),
                product_id=int(inv.product_id),
                warehouse_id=int(inv.warehouse_id),
                quantity_on_hand=int(inv.quantity_on_hand),
                quantity_reserved=int(inv.quantity_reserved),
                quantity_available=int(inv.quantity_available),
                quantity_on_order=int(inv.quantity_on_order),
                reorder_point=int(inv.reorder_point),
                reorder_quantity=int(inv.reorder_quantity),
                safety_stock=int(inv.safety_stock) if inv.safety_stock else 0,
                max_stock=int(inv.max_stock) if inv.max_stock else 0,
                average_daily_usage=float(inv.average_daily_usage) if inv.average_daily_usage else 0.0,
                average_lead_time_days=float(inv.average_lead_time_days) if inv.average_lead_time_days else 0.0,
                status=inv.status.value if inv.status else "AVAILABLE",
                bin_location=inv.bin_location,
                aisle=inv.aisle,
                shelf=inv.shelf,
                created_at=inv.created_at.isoformat() if inv.created_at else "",
                updated_at=inv.updated_at.isoformat() if inv.updated_at else None,
                product_name=product.name if product else "Unknown",
                product_sku=product.sku if product else "N/A",
                warehouse_code=warehouse.code if warehouse else "N/A",
                warehouse_name=warehouse.name if warehouse else "Unknown",
            )
        )

    return items


@router.get("/{product_id}/{warehouse_id}", response_model=InventoryResponse)
async def get_inventory(
    product_id: int,
    warehouse_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Inventory).where(
            and_(
                Inventory.product_id == product_id,
                Inventory.warehouse_id == warehouse_id,
            )
        )
    )
    inventory = result.scalar_one_or_none()

    if not inventory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory not found",
        )

    return InventoryResponse.model_validate(inventory)


@router.put("/{product_id}/{warehouse_id}", response_model=InventoryResponse)
async def update_inventory(
    product_id: int,
    warehouse_id: int,
    inventory_data: InventoryUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Inventory).where(
            and_(
                Inventory.product_id == product_id,
                Inventory.warehouse_id == warehouse_id,
            )
        )
    )
    inventory = result.scalar_one_or_none()

    if not inventory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory not found",
        )

    update_data = inventory_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(inventory, field, value)

    await db.flush()
    await db.refresh(inventory)

    return InventoryResponse.model_validate(inventory)


@router.get("/low-stock", response_model=List[LowStockAlert])
async def get_low_stock_alerts(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Inventory).options(
            selectinload(Inventory.product),
            selectinload(Inventory.warehouse)
        ).where(Inventory.quantity_on_hand <= Inventory.reorder_point)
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


@router.post("/adjustments", response_model=InventoryAdjustmentResponse, status_code=status.HTTP_201_CREATED)
async def create_inventory_adjustment(
    adjustment_data: InventoryAdjustmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Inventory).where(
            and_(
                Inventory.product_id == adjustment_data.product_id,
                Inventory.warehouse_id == adjustment_data.warehouse_id,
            )
        )
    )
    inventory = result.scalar_one_or_none()

    if not inventory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Inventory not found",
        )

    quantity_before = inventory.quantity_on_hand
    
    if adjustment_data.adjustment_type == "increase":
        inventory.quantity_on_hand += adjustment_data.adjustment_quantity
    elif adjustment_data.adjustment_type == "decrease":
        inventory.quantity_on_hand -= adjustment_data.adjustment_quantity
        if inventory.quantity_on_hand < 0:
            inventory.quantity_on_hand = 0
    else:
        inventory.quantity_on_hand = adjustment_data.adjustment_quantity
    
    quantity_after = inventory.quantity_on_hand
    
    transaction = InventoryTransaction(
        inventory_id=inventory.id,
        transaction_type=InventoryTransactionType.ADJUSTMENT,
        quantity=adjustment_data.adjustment_quantity,
        quantity_before=quantity_before,
        quantity_after=quantity_after,
        reference_type="manual_adjustment",
        notes=adjustment_data.reason,
        performed_by=current_user.username,
    )
    db.add(transaction)
    await db.flush()
    await db.refresh(transaction)

    return InventoryAdjustmentResponse(
        id=transaction.id,
        inventory_id=transaction.inventory_id,
        transaction_type=transaction.transaction_type.value,
        quantity=transaction.quantity,
        quantity_before=transaction.quantity_before,
        quantity_after=transaction.quantity_after,
        reason=transaction.notes,
        performed_by=transaction.performed_by,
        created_at=str(transaction.created_at),
    )
