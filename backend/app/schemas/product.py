from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, List
from datetime import datetime
from enum import Enum


class ProductCategoryEnum(str, Enum):
    RAW_MATERIAL = "RAW_MATERIAL"
    WORK_IN_PROGRESS = "WORK_IN_PROGRESS"
    FINISHED_GOOD = "FINISHED_GOOD"
    SPARE_PART = "SPARE_PART"


class ProductStatusEnum(str, Enum):
    ACTIVE = "ACTIVE"
    DISCONTINUED = "DISCONTINUED"
    OBSOLETE = "OBSOLETE"


class ProductBase(BaseModel):
    sku: str = Field(..., min_length=1, max_length=50, pattern=r"^[A-Za-z0-9\-_]+$")
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    category: ProductCategoryEnum = ProductCategoryEnum.FINISHED_GOOD
    unit_of_measure: str = Field(default="EA", max_length=20)
    weight_kg: Optional[float] = Field(None, ge=0)
    dimensions_cm: Optional[str] = Field(None, max_length=50)
    standard_cost: Optional[float] = Field(None, ge=0)
    standard_price: Optional[float] = Field(None, ge=0)
    lead_time_days: int = Field(default=0, ge=0)
    min_order_quantity: int = Field(default=1, ge=1)
    safety_stock_days: int = Field(default=0, ge=0)
    preferred_supplier_id: Optional[int] = None
    is_tracked: bool = True
    is_perishable: bool = False
    shelf_life_days: Optional[int] = Field(None, ge=0)

    @field_validator('sku')
    @classmethod
    def validate_sku(cls, v: str) -> str:
        return v.strip().upper()


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = Field(None, max_length=2000)
    category: Optional[ProductCategoryEnum] = None
    unit_of_measure: Optional[str] = Field(None, max_length=20)
    weight_kg: Optional[float] = Field(None, ge=0)
    dimensions_cm: Optional[str] = Field(None, max_length=50)
    standard_cost: Optional[float] = Field(None, ge=0)
    standard_price: Optional[float] = Field(None, ge=0)
    lead_time_days: Optional[int] = Field(None, ge=0)
    min_order_quantity: Optional[int] = Field(None, ge=1)
    safety_stock_days: Optional[int] = Field(None, ge=0)
    preferred_supplier_id: Optional[int] = None
    is_tracked: Optional[bool] = None
    is_perishable: Optional[bool] = None
    shelf_life_days: Optional[int] = Field(None, ge=0)
    status: Optional[ProductStatusEnum] = None


class ProductResponse(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: ProductStatusEnum
    created_at: datetime
    updated_at: Optional[datetime] = None


class ProductListResponse(BaseModel):
    items: List[ProductResponse]
    total: int
    page: int
    page_size: int
    pages: int
