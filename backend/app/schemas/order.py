from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Optional, List
from enum import Enum


class OrderType(str, Enum):
    PURCHASE = "PURCHASE"
    TRANSFER = "TRANSFER"


class OrderStatus(str, Enum):
    DRAFT = "DRAFT"
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class OrderItemBase(BaseModel):
    product_id: int
    quantity: int
    unit_price: float


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemResponse(OrderItemBase):
    id: int
    order_id: int
    received_quantity: int = 0

    model_config = ConfigDict(from_attributes=True)


class OrderBase(BaseModel):
    order_type: OrderType
    supplier_id: Optional[int] = None
    source_warehouse_id: Optional[int] = None
    target_warehouse_id: int
    expected_date: Optional[datetime] = None
    notes: Optional[str] = None


class OrderCreate(OrderBase):
    items: List[OrderItemCreate]


class OrderUpdate(BaseModel):
    status: Optional[OrderStatus] = None
    expected_date: Optional[datetime] = None
    notes: Optional[str] = None


class OrderResponse(BaseModel):
    id: int
    order_type: OrderType
    status: OrderStatus
    supplier_id: Optional[int] = None
    source_warehouse_id: Optional[int] = None
    target_warehouse_id: int
    expected_date: Optional[datetime] = None
    actual_date: Optional[datetime] = None
    notes: Optional[str] = None
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)


class PaginatedOrderResponse(BaseModel):
    items: List[OrderResponse]
    total: int
    page: int
    page_size: int
    pages: int
