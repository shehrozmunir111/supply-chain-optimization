from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from enum import Enum


class InventoryStatus(str, Enum):
    AVAILABLE = "AVAILABLE"
    RESERVED = "RESERVED"
    QUARANTINE = "QUARANTINE"
    DAMAGED = "DAMAGED"


class InventoryBase(BaseModel):
    product_id: int
    warehouse_id: int
    quantity_on_hand: int = 0
    quantity_reserved: int = 0
    quantity_available: int = 0
    quantity_on_order: int = 0
    reorder_point: int = 0
    reorder_quantity: int = 0
    safety_stock: int = 0
    max_stock: Optional[int] = None
    average_daily_usage: float = 0.0
    average_lead_time_days: float = 0.0
    bin_location: Optional[str] = None
    aisle: Optional[str] = None
    shelf: Optional[str] = None


class InventoryCreate(InventoryBase):
    pass


class InventoryUpdate(BaseModel):
    quantity_on_hand: Optional[int] = None
    quantity_reserved: Optional[int] = None
    quantity_available: Optional[int] = None
    quantity_on_order: Optional[int] = None
    reorder_point: Optional[int] = None
    reorder_quantity: Optional[int] = None
    safety_stock: Optional[int] = None
    max_stock: Optional[int] = None
    average_daily_usage: Optional[float] = None
    average_lead_time_days: Optional[float] = None
    status: Optional[InventoryStatus] = None
    bin_location: Optional[str] = None
    aisle: Optional[str] = None
    shelf: Optional[str] = None


class InventoryResponse(InventoryBase):
    id: int
    status: InventoryStatus
    last_replenishment_date: Optional[datetime] = None
    last_count_date: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class InventoryWithDetailsResponse(InventoryResponse):
    product_name: str
    product_sku: str
    warehouse_code: str
    warehouse_name: str


class LowStockAlert(BaseModel):
    id: int
    product_id: int
    warehouse_id: int
    product_name: str
    product_sku: str
    warehouse_code: str
    current_quantity: int
    reorder_point: int
    days_until_stockout: int
    alert_type: str

    model_config = ConfigDict(from_attributes=True)
