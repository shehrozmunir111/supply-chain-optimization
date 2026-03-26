from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.forecast import Forecast
from app.models.demand import DemandHistory

router = APIRouter()


class ForecastResponse(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    forecast_date: datetime
    horizon_days: int
    predicted_quantity: float
    confidence_lower: Optional[float] = None
    confidence_upper: Optional[float] = None
    model_type: str
    created_at: datetime

    model_config = {"from_attributes": True}


class DemandHistoryResponse(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    date: datetime
    quantity: int
    created_at: datetime

    model_config = {"from_attributes": True}


@router.get("/history", response_model=List[DemandHistoryResponse])
async def get_demand_history(
    product_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(DemandHistory)

    if product_id:
        query = query.where(DemandHistory.product_id == product_id)
    if warehouse_id:
        query = query.where(DemandHistory.warehouse_id == warehouse_id)
    if start_date:
        query = query.where(DemandHistory.date >= start_date)
    if end_date:
        query = query.where(DemandHistory.date <= end_date)

    query = query.order_by(DemandHistory.date.desc()).limit(100)

    result = await db.execute(query)
    history = result.scalars().all()

    return [DemandHistoryResponse.model_validate(h) for h in history]


@router.get("/predictions", response_model=List[ForecastResponse])
async def get_predictions(
    product_id: Optional[int] = None,
    warehouse_id: Optional[int] = None,
    horizon_days: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = select(Forecast)

    if product_id:
        query = query.where(Forecast.product_id == product_id)
    if warehouse_id:
        query = query.where(Forecast.warehouse_id == warehouse_id)
    if horizon_days:
        query = query.where(Forecast.horizon_days == horizon_days)

    query = query.order_by(Forecast.forecast_date.desc()).limit(50)

    result = await db.execute(query)
    forecasts = result.scalars().all()

    return [ForecastResponse.model_validate(f) for f in forecasts]


@router.post("/train", status_code=status.HTTP_202_ACCEPTED)
async def trigger_model_training(
    product_id: int,
    warehouse_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return {
        "message": "Model training triggered",
        "product_id": product_id,
        "warehouse_id": warehouse_id,
        "status": "queued",
    }


@router.get("/models")
async def list_models(
    current_user: User = Depends(get_current_user),
):
    return {
        "models": [
            {"name": "Prophet", "type": "prophet", "description": "Facebook Prophet time series forecasting"},
            {"name": "LSTM", "type": "lstm", "description": "Long Short-Term Memory neural network"},
            {"name": "ARIMA", "type": "arima", "description": "AutoRegressive Integrated Moving Average"},
            {"name": "Ensemble", "type": "ensemble", "description": "Combination of multiple models"},
        ]
    }
