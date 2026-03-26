from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class DemandHistory(Base):
    __tablename__ = "demand_history"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=True)
    date = Column(DateTime(timezone=True), nullable=False)
    quantity = Column(Float, nullable=False)
    unit_price = Column(Float)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    product = relationship("Product", back_populates="demand_history")

    __table_args__ = (
        Index("ix_demand_history_product_warehouse_date", "product_id", "warehouse_id", "date"),
    )
