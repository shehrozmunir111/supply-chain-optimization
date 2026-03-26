from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Enum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class InventoryTransactionType(enum.Enum):
    RECEIPT = "receipt"
    ISSUE = "issue"
    ADJUSTMENT = "adjustment"
    TRANSFER_IN = "transfer_in"
    TRANSFER_OUT = "transfer_out"
    RETURN = "return"
    DAMAGE = "damage"
    THEFT = "theft"


class InventoryStatus(enum.Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    QUARANTINE = "QUARANTINE"
    DAMAGED = "DAMAGED"


class Inventory(Base):
    __tablename__ = "inventory"
    __table_args__ = (
        Index("ix_inventory_product_warehouse", "product_id", "warehouse_id", unique=True),
        Index("ix_inventory_low_stock", "warehouse_id", "reorder_point"),
    )

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False, index=True)
    
    quantity_on_hand = Column(Integer, default=0)
    quantity_reserved = Column(Integer, default=0)
    quantity_available = Column(Integer, default=0)
    quantity_on_order = Column(Integer, default=0)
    
    reorder_point = Column(Integer, default=0, index=True)
    reorder_quantity = Column(Integer, default=0)
    safety_stock = Column(Integer, default=0)
    max_stock = Column(Integer)
    
    average_daily_usage = Column(Float, default=0.0)
    average_lead_time_days = Column(Float, default=0.0)
    
    last_replenishment_date = Column(DateTime(timezone=True))
    last_count_date = Column(DateTime(timezone=True))
    
    status = Column(Enum(InventoryStatus, name="inventory_status"), default=InventoryStatus.AVAILABLE, index=True)
    
    bin_location = Column(String(50))
    aisle = Column(String(20))
    shelf = Column(String(20))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    product = relationship("Product", back_populates="inventory_items")
    warehouse = relationship("Warehouse", back_populates="inventory_items")
    transactions = relationship("InventoryTransaction", back_populates="inventory")


class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"
    __table_args__ = (
        Index("ix_inventory_transactions_inventory_date", "inventory_id", "created_at"),
    )

    id = Column(Integer, primary_key=True, index=True)
    inventory_id = Column(Integer, ForeignKey("inventory.id"), nullable=False, index=True)
    transaction_type = Column(Enum(InventoryTransactionType, name="inventory_transaction_type"), nullable=False, index=True)
    quantity = Column(Integer, nullable=False)
    quantity_before = Column(Integer, nullable=False)
    quantity_after = Column(Integer, nullable=False)
    
    reference_type = Column(String(50))
    reference_id = Column(Integer)
    
    notes = Column(Text)
    performed_by = Column(String(255))
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)

    inventory = relationship("Inventory", back_populates="transactions")
