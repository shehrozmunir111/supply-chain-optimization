from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
import numpy as np


class ForecastingService:
    @staticmethod
    async def get_demand_history(
        db: AsyncSession,
        product_id: Optional[int] = None,
        warehouse_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[Dict[str, Any]]:
        from app.models.demand import DemandHistory
        
        query = select(DemandHistory)
        
        if product_id:
            query = query.where(DemandHistory.product_id == product_id)
        if warehouse_id:
            query = query.where(DemandHistory.warehouse_id == warehouse_id)
        if start_date:
            query = query.where(DemandHistory.date >= start_date)
        if end_date:
            query = query.where(DemandHistory.date <= end_date)
        
        query = query.order_by(DemandHistory.date.desc()).limit(limit)
        result = await db.execute(query)
        history = result.scalars().all()
        
        return [
            {
                "id": h.id,
                "product_id": h.product_id,
                "warehouse_id": h.warehouse_id,
                "date": h.date,
                "quantity": h.quantity,
                "created_at": h.created_at,
            }
            for h in history
        ]

    @staticmethod
    async def calculate_simple_moving_average(
        quantities: List[float], 
        window: int = 7
    ) -> float:
        if not quantities:
            return 0.0
        window = min(window, len(quantities))
        return float(np.mean(quantities[-window:]))

    @staticmethod
    async def calculate_exponential_smoothing(
        quantities: List[float],
        alpha: float = 0.3,
    ) -> float:
        if not quantities:
            return 0.0
        result = quantities[0]
        for q in quantities[1:]:
            result = alpha * q + (1 - alpha) * result
        return float(result)

    @staticmethod
    async def predict_demand(
        historical_data: List[float],
        horizon_days: int = 30,
        model_type: str = "simple_moving_average",
    ) -> Dict[str, Any]:
        if not historical_data:
            return {
                "predicted_quantity": 0.0,
                "confidence_lower": 0.0,
                "confidence_upper": 0.0,
            }
        
        if model_type == "simple_moving_average":
            predicted = await ForecastingService.calculate_simple_moving_average(
                historical_data, window=7
            )
        elif model_type == "exponential_smoothing":
            predicted = await ForecastingService.calculate_exponential_smoothing(
                historical_data
            )
        else:
            predicted = await ForecastingService.calculate_simple_moving_average(
                historical_data
            )
        
        std_dev = float(np.std(historical_data)) if len(historical_data) > 1 else 0
        
        return {
            "predicted_quantity": predicted * horizon_days,
            "confidence_lower": max(0, predicted * horizon_days - 1.96 * std_dev * np.sqrt(horizon_days)),
            "confidence_upper": predicted * horizon_days + 1.96 * std_dev * np.sqrt(horizon_days),
        }

    @staticmethod
    async def calculate_daily_demand_rate(
        historical_data: List[float],
        days: int = 30,
    ) -> float:
        if not historical_data:
            return 0.0
        window = min(days, len(historical_data))
        return float(np.mean(historical_data[-window:]))

    @staticmethod
    async def calculate_trend(
        historical_data: List[float],
    ) -> str:
        if len(historical_data) < 7:
            return "stable"
        
        recent = np.mean(historical_data[-7:])
        previous = np.mean(historical_data[-14:-7]) if len(historical_data) >= 14 else recent
        
        if recent > previous * 1.1:
            return "increasing"
        elif recent < previous * 0.9:
            return "decreasing"
        return "stable"
