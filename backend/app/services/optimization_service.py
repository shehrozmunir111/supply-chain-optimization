from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Dict, Any
import math

from app.models.inventory import Inventory
from app.models.product import Product
from app.core.config import settings


class OptimizationService:
    @staticmethod
    async def calculate_eoq(
        annual_demand: float,
        ordering_cost: float,
        holding_cost: float,
    ) -> float:
        if holding_cost <= 0 or ordering_cost <= 0:
            return 0
        eoq = math.sqrt((2 * annual_demand * ordering_cost) / holding_cost)
        return round(eoq, 2)

    @staticmethod
    async def calculate_reorder_point(
        daily_demand: float,
        lead_time_days: int,
        safety_stock: float,
    ) -> float:
        rop = (daily_demand * lead_time_days) + safety_stock
        return round(rop, 2)

    @staticmethod
    async def calculate_safety_stock(
        daily_demand: float,
        lead_time_variance: float,
        service_level: float = 1.65,
    ) -> float:
        safety_stock = service_level * daily_demand * math.sqrt(lead_time_variance)
        return round(safety_stock, 2)

    @staticmethod
    async def get_reorder_recommendations(db: AsyncSession) -> List[Dict[str, Any]]:
        result = await db.execute(
            select(Inventory).where(Inventory.quantity_on_hand <= Inventory.reorder_point)
        )
        low_stock_items = result.scalars().all()

        recommendations = []
        for inv in low_stock_items:
            days_until_stockout = 0
            if inv.average_daily_usage > 0:
                days_until_stockout = int(inv.quantity_on_hand / inv.average_daily_usage)

            priority_score = 100 - min(days_until_stockout, 99) if days_until_stockout > 0 else 100

            recommended_qty = inv.reorder_quantity or (inv.average_daily_usage * 30)
            estimated_cost = recommended_qty * (inv.product.standard_cost or 0)

            recommendations.append({
                "product_id": inv.product_id,
                "warehouse_id": inv.warehouse_id,
                "recommendation_type": "reorder",
                "priority_score": priority_score,
                "recommended_quantity": recommended_qty,
                "estimated_cost": estimated_cost,
                "days_until_stockout": days_until_stockout,
                "current_quantity": inv.quantity_on_hand,
                "reorder_point": inv.reorder_point,
            })

        return sorted(recommendations, key=lambda x: x["priority_score"], reverse=True)

    @staticmethod
    async def get_transfer_suggestions(db: AsyncSession) -> List[Dict[str, Any]]:
        result = await db.execute(select(Inventory))
        all_inventory = result.scalars().all()

        product_warehouses: Dict[int, List[Inventory]] = {}
        for inv in all_inventory:
            if inv.product_id not in product_warehouses:
                product_warehouses[inv.product_id] = []
            product_warehouses[inv.product_id].append(inv)

        suggestions = []
        for product_id, inventories in product_warehouses.items():
            surplus = [inv for inv in inventories if inv.quantity_on_hand > inv.reorder_point * 1.5]
            deficit = [inv for inv in inventories if inv.quantity_on_hand <= inv.reorder_point]

            for sur in surplus:
                for def_ in deficit:
                    transfer_qty = min(
                        sur.quantity_on_hand - sur.reorder_point,
                        def_.reorder_point - def_.quantity_on_hand,
                    )
                    if transfer_qty > 0:
                        suggestions.append({
                            "from_warehouse_id": sur.warehouse_id,
                            "to_warehouse_id": def_.warehouse_id,
                            "product_id": product_id,
                            "quantity": transfer_qty,
                            "estimated_cost": 0,
                            "priority": 80,
                        })

        return suggestions
