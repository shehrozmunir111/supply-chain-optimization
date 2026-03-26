from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Text, Enum, ForeignKey, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class ProductStatus(enum.Enum):
    ACTIVE = "ACTIVE"
    DISCONTINUED = "DISCONTINUED"
    OBSOLETE = "OBSOLETE"


class ProductCategory(enum.Enum):
    RAW_MATERIAL = "RAW_MATERIAL"
    WORK_IN_PROGRESS = "WORK_IN_PROGRESS"
    FINISHED_GOOD = "FINISHED_GOOD"
    SPARE_PART = "SPARE_PART"


class Product(Base):
    __tablename__ = "products"
    __table_args__ = (
        Index("ix_products_category_status", "category", "status"),
        Index("ix_products_name", "name"),
        Index("ix_products_created_at", "created_at"),
        Index("ix_products_metadata", "custom_metadata", postgresql_using="gin"),
    )

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    category = Column(Enum(ProductCategory, name="product_category"), default=ProductCategory.FINISHED_GOOD, index=True)
    status = Column(Enum(ProductStatus, name="product_status"), default=ProductStatus.ACTIVE, index=True)
    
    unit_of_measure = Column(String(20), default="EA")
    weight_kg = Column(Float)
    dimensions_cm = Column(String(50))
    
    standard_cost = Column(Float)
    standard_price = Column(Float)
    
    lead_time_days = Column(Integer, default=0)
    min_order_quantity = Column(Integer, default=1)
    safety_stock_days = Column(Integer, default=0)
    
    preferred_supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True, index=True)
    
    is_tracked = Column(Boolean, default=True)
    is_perishable = Column(Boolean, default=False)
    shelf_life_days = Column(Integer, nullable=True)
    
    custom_metadata = Column(JSONB, default={})
    tags = Column(JSONB, default=list)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    supplier = relationship("Supplier", back_populates="products", foreign_keys=[preferred_supplier_id])
    inventory_items = relationship("Inventory", back_populates="product")
    demand_history = relationship("DemandHistory", back_populates="product")
    purchase_orders = relationship("OrderItem", back_populates="product")
