from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional
from enum import Enum


class WarehouseType(str, Enum):
    DISTRIBUTION_CENTER = "DISTRIBUTION_CENTER"
    REGIONAL_WAREHOUSE = "REGIONAL_WAREHOUSE"
    LOCAL_WAREHOUSE = "LOCAL_WAREHOUSE"
    CROSS_DOCK = "CROSS_DOCK"


class WarehouseBase(BaseModel):
    code: str
    name: str
    description: Optional[str] = None
    warehouse_type: WarehouseType = WarehouseType.LOCAL_WAREHOUSE
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: str = "USA"
    postal_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    capacity_cubic_meters: Optional[float] = None
    capacity_weight_kg: Optional[float] = None
    is_transfer_enabled: bool = True
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    operating_hours: Optional[str] = None


class WarehouseCreate(WarehouseBase):
    pass


class WarehouseUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    warehouse_type: Optional[WarehouseType] = None
    address_line1: Optional[str] = None
    address_line2: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    capacity_cubic_meters: Optional[float] = None
    capacity_weight_kg: Optional[float] = None
    is_transfer_enabled: Optional[bool] = None
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    operating_hours: Optional[str] = None
    is_active: Optional[bool] = None


class WarehouseResponse(WarehouseBase):
    id: int
    current_utilization: float
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
