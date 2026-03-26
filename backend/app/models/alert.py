from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class AlertType(enum.Enum):
    LOW_STOCK = "low_stock"
    STOCKOUT = "stockout"
    EXPIRY_WARNING = "expiry_warning"
    DEMAND_SPIKE = "demand_spike"
    DELIVERY_DELAY = "delivery_delay"
    REORDER_POINT = "reorder_point"


class AlertSeverity(enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_type = Column(Enum(AlertType), nullable=False)
    severity = Column(Enum(AlertSeverity), default=AlertSeverity.MEDIUM)
    
    product_id = Column(Integer, ForeignKey("products.id"), nullable=True)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=True)
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True)
    
    title = Column(String(200), nullable=False)
    message = Column(Text)
    
    current_quantity = Column(Float)
    reorder_point = Column(Float)
    days_until_stockout = Column(Integer)
    
    is_read = Column(Boolean, default=False)
    is_resolved = Column(Boolean, default=False)
    resolved_by = Column(Integer, ForeignKey("users.id"))
    resolved_at = Column(DateTime(timezone=True))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    product = relationship("Product")
    warehouse = relationship("Warehouse")
    supplier = relationship("Supplier")
