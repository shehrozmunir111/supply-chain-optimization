from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class ForecastModelType(enum.Enum):
    PROPHET = "prophet"
    LSTM = "lstm"
    ARIMA = "arima"
    ENSEMBLE = "ensemble"


class Forecast(Base):
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)
    
    forecast_date = Column(DateTime(timezone=True), nullable=False)
    horizon_days = Column(Integer, nullable=False)
    predicted_quantity = Column(Float, nullable=False)
    confidence_lower = Column(Float)
    confidence_upper = Column(Float)
    model_type = Column(Enum(ForecastModelType), nullable=False)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product")
