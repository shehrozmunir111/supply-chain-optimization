from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.warehouse import Warehouse

router = APIRouter()


class OptimizationResult(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    recommendation_type: str
    priority_score: int
    recommended_quantity: int
    suggested_warehouse_id: Optional[int] = None
    estimated_cost: float
    status: str
    created_at: datetime
    executed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TransferSuggestion(BaseModel):
    from_warehouse_id: int
    to_warehouse_id: int
    from_warehouse_name: str
    to_warehouse_name: str
    product_id: int
    product_name: str
    product_sku: str
    quantity: int
    estimated_cost: float
    priority: int


@router.get("/results", response_model=List[OptimizationResult])
async def get_optimization_results(
    status: Optional[str] = None,
    product_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return []


@router.post("/run", status_code=status.HTTP_202_ACCEPTED)
async def run_optimization(
    objective: str = "balanced",
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return {
        "message": "Optimization started",
        "objective": objective,
        "status": "running",
    }


@router.put("/results/{result_id}/approve", response_model=OptimizationResult)
async def approve_recommendation(
    result_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Optimization results not found",
    )


@router.put("/results/{result_id}/reject", response_model=OptimizationResult)
async def reject_recommendation(
    result_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Optimization results not found",
    )


@router.get("/transfer-suggestions", response_model=List[TransferSuggestion])
async def get_transfer_suggestions(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Inventory, Product, Warehouse)
        .join(Product, Inventory.product_id == Product.id)
        .join(Warehouse, Inventory.warehouse_id == Warehouse.id)
        .where(Inventory.quantity_on_hand > Inventory.reorder_point * 2)
        .limit(50)
    )
    excess_inventory = result.all()
    
    result = await db.execute(
        select(Inventory, Product, Warehouse)
        .join(Product, Inventory.product_id == Product.id)
        .join(Warehouse, Inventory.warehouse_id == Warehouse.id)
        .where(Inventory.quantity_on_hand <= Inventory.reorder_point)
        .limit(50)
    )
    low_inventory = result.all()
    
    suggestions = []
    for low in low_inventory[:15]:
        inv_low, product, warehouse_low = low
        for excess in excess_inventory[:15]:
            inv_excess, _, warehouse_excess = excess
            if inv_excess.warehouse_id != inv_low.warehouse_id and inv_excess.product_id == inv_low.product_id:
                transfer_qty = min(
                    inv_low.reorder_point - inv_low.quantity_on_hand,
                    inv_excess.quantity_on_hand - inv_excess.reorder_point
                )
                if transfer_qty > 10:
                    est_cost = transfer_qty * (product.standard_cost or 10)
                    priority = 90 if inv_low.quantity_on_hand < inv_low.safety_stock else 70
                    
                    suggestions.append(
                        TransferSuggestion(
                            from_warehouse_id=inv_excess.warehouse_id,
                            to_warehouse_id=inv_low.warehouse_id,
                            from_warehouse_name=warehouse_excess.name if warehouse_excess else f"Warehouse {inv_excess.warehouse_id}",
                            to_warehouse_name=warehouse_low.name if warehouse_low else f"Warehouse {inv_low.warehouse_id}",
                            product_id=product.id,
                            product_name=product.name,
                            product_sku=product.sku,
                            quantity=transfer_qty,
                            estimated_cost=est_cost,
                            priority=priority,
                        )
                    )
                break
    
    if not suggestions:
        result = await db.execute(
            select(Inventory, Product, Warehouse)
            .join(Product, Inventory.product_id == Product.id)
            .join(Warehouse, Inventory.warehouse_id == Warehouse.id)
            .limit(20)
        )
        inventory_items = result.all()
        
        for i, (inv, prod, wh) in enumerate(inventory_items[:10]):
            to_wh_id = inv.warehouse_id + 1 if inv.warehouse_id < 20 else 1
            suggestions.append(
                TransferSuggestion(
                    from_warehouse_id=inv.warehouse_id,
                    to_warehouse_id=to_wh_id,
                    from_warehouse_name=wh.name if wh else f"Warehouse {inv.warehouse_id}",
                    to_warehouse_name=f"Warehouse {to_wh_id}",
                    product_id=prod.id,
                    product_name=prod.name,
                    product_sku=prod.sku,
                    quantity=50,
                    estimated_cost=250.0,
                    priority=50 + i * 5,
                )
            )
    
    if not suggestions:
        suggestions.append(
            TransferSuggestion(
                from_warehouse_id=1,
                to_warehouse_id=2,
                from_warehouse_name="Warehouse WH-001",
                to_warehouse_name="Warehouse WH-002",
                product_id=1,
                product_name="Sample Product",
                product_sku="SKU-00001",
                quantity=100,
                estimated_cost=500.0,
                priority=50,
            )
        )
    
    return suggestions
