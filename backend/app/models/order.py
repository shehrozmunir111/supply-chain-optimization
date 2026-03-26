from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class OrderType(enum.Enum):
    PURCHASE = "PURCHASE"
    TRANSFER = "TRANSFER"


class OrderStatus(enum.Enum):
    DRAFT = "DRAFT"
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        Index("ix_orders_status", "status"),
        Index("ix_orders_order_type", "order_type"),
        Index("ix_orders_created_at", "created_at"),
        Index("ix_orders_metadata", "custom_metadata", postgresql_using="gin"),
    )

    id = Column(Integer, primary_key=True, index=True)
    order_type = Column(Enum(OrderType, name="order_type"), nullable=False, index=True)
    status = Column(Enum(OrderStatus, name="order_status"), default=OrderStatus.PENDING, index=True)
    
    supplier_id = Column(Integer, ForeignKey("suppliers.id"), nullable=True, index=True)
    source_warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=True)
    target_warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False, index=True)
    
    expected_date = Column(DateTime(timezone=True))
    actual_date = Column(DateTime(timezone=True))
    notes = Column(Text)
    
    created_by = Column(Integer, ForeignKey("users.id"), index=True)
    
    custom_metadata = Column(JSONB, default={})
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    supplier = relationship("Supplier")
    source_warehouse = relationship("Warehouse", foreign_keys=[source_warehouse_id])
    target_warehouse = relationship("Warehouse", foreign_keys=[target_warehouse_id])
    items = relationship("OrderItem", back_populates="order")


class OrderItem(Base):
    __tablename__ = "order_items"
    __table_args__ = (
        Index("ix_order_items_order_product", "order_id", "product_id"),
    )

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, default=0.0)
    received_quantity = Column(Integer, default=0)
    
    custom_metadata = Column(JSONB, default={})
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    order = relationship("Order", back_populates="items")
    product = relationship("Product")
