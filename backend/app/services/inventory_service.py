from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import Optional, List

from app.models.inventory import Inventory, InventoryStatus
from app.schemas.inventory import InventoryCreate, InventoryUpdate


class InventoryService:
    @staticmethod
    async def get_inventory(
        db: AsyncSession,
        warehouse_id: Optional[int] = None,
        product_id: Optional[int] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> List[Inventory]:
        query = select(Inventory)

        if warehouse_id:
            query = query.where(Inventory.warehouse_id == warehouse_id)
        if product_id:
            query = query.where(Inventory.product_id == product_id)

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await db.execute(query)
        return list(result.scalars().all())

    @staticmethod
    async def get_inventory_by_product_warehouse(
        db: AsyncSession, product_id: int, warehouse_id: int
    ) -> Optional[Inventory]:
        result = await db.execute(
            select(Inventory).where(
                and_(
                    Inventory.product_id == product_id,
                    Inventory.warehouse_id == warehouse_id,
                )
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_low_stock_items(db: AsyncSession) -> List[Inventory]:
        result = await db.execute(
            select(Inventory).where(Inventory.quantity_on_hand <= Inventory.reorder_point)
        )
        return list(result.scalars().all())

    @staticmethod
    async def update_inventory(
        db: AsyncSession, inventory: Inventory, inventory_data: InventoryUpdate
    ) -> Inventory:
        update_data = inventory_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(inventory, field, value)
        await db.flush()
        await db.refresh(inventory)
        return inventory

    @staticmethod
    async def calculate_available_quantity(inventory: Inventory) -> int:
        return max(0, inventory.quantity_on_hand - inventory.quantity_reserved)

    @staticmethod
    async def calculate_days_until_stockout(inventory: Inventory) -> int:
        if inventory.average_daily_usage <= 0:
            return 999
        return int(inventory.quantity_on_hand / inventory.average_daily_usage)
