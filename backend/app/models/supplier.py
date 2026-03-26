from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class SupplierStatus(enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    SUSPENDED = "suspended"


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(Integer, primary_key=True, index=True)
    supplier_code = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text)
    status = Column(Enum(SupplierStatus), default=SupplierStatus.ACTIVE)
    
    contact_name = Column(String(255))
    contact_email = Column(String(255))
    contact_phone = Column(String(50))
    
    address = Column(Text)
    city = Column(String(100))
    country = Column(String(100))
    
    payment_terms = Column(String(100))
    currency = Column(String(3), default="USD")
    
    rating = Column(Float)
    on_time_delivery_rate = Column(Float)
    quality_score = Column(Float)
    
    lead_time_days = Column(Integer)
    moq = Column(Integer, default=1)
    
    minimum_order_value = Column(Float)
    
    erp_supplier_id = Column(String(100))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    products = relationship("Product", back_populates="supplier", foreign_keys="Product.preferred_supplier_id")
