from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, Enum, Text, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum

from app.db.session import Base


class WarehouseType(enum.Enum):
    DISTRIBUTION_CENTER = "DISTRIBUTION_CENTER"
    REGIONAL_WAREHOUSE = "REGIONAL_WAREHOUSE"
    LOCAL_WAREHOUSE = "LOCAL_WAREHOUSE"
    CROSS_DOCK = "CROSS_DOCK"


class Warehouse(Base):
    __tablename__ = "warehouses"
    __table_args__ = (
        Index("ix_warehouses_city", "city"),
        Index("ix_warehouses_is_active", "is_active"),
        Index("ix_warehouses_metadata", "custom_metadata", postgresql_using="gin"),
    )

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=False, index=True)
    description = Column(Text)
    warehouse_type = Column(Enum(WarehouseType, name="warehouse_type"), default=WarehouseType.LOCAL_WAREHOUSE)
    
    address_line1 = Column(String(255))
    address_line2 = Column(String(255))
    city = Column(String(100))
    state = Column(String(100))
    country = Column(String(100), default="USA")
    postal_code = Column(String(20))
    
    latitude = Column(Float)
    longitude = Column(Float)
    
    capacity_cubic_meters = Column(Float)
    capacity_weight_kg = Column(Float)
    current_utilization = Column(Float, default=0.0)
    
    is_active = Column(Boolean, default=True)
    is_transfer_enabled = Column(Boolean, default=True)
    
    contact_name = Column(String(255))
    contact_phone = Column(String(50))
    contact_email = Column(String(255))
    
    operating_hours = Column(String(100))
    
    custom_metadata = Column(JSONB, default={})
    operating_config = Column(JSONB, default={})
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    inventory_items = relationship("Inventory", back_populates="warehouse")
    outgoing_transfers = relationship("Transfer", back_populates="from_warehouse", foreign_keys="Transfer.from_warehouse_id")
    incoming_transfers = relationship("Transfer", back_populates="to_warehouse", foreign_keys="Transfer.to_warehouse_id")
