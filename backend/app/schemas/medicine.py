"""
Medicine Schemas
Pydantic models for medicine operations.
"""
from pydantic import BaseModel
from typing import Optional
from decimal import Decimal
from datetime import date


class MedicineBase(BaseModel):
    """Base medicine schema."""
    MED_NAME: str
    CATEGORY: Optional[str] = None
    MED_PRICE: Decimal
    LOCATION_RACK: Optional[str] = None


class MedicineCreate(MedicineBase):
    """Schema for creating a new medicine."""
    MED_ID: str
    MED_QTY: int = 0


class MedicineUpdate(BaseModel):
    """Schema for updating a medicine."""
    MED_NAME: Optional[str] = None
    MED_QTY: Optional[int] = None
    CATEGORY: Optional[str] = None
    MED_PRICE: Optional[Decimal] = None
    LOCATION_RACK: Optional[str] = None


class MedicineResponse(MedicineBase):
    """Medicine response schema."""
    MED_ID: str
    MED_QTY: int
    is_low_stock: bool
    nearest_expiry: Optional[date] = None
    expiry_status: Optional[str] = None  # "expired", "expiring_soon", "ok", or None
    days_until_expiry: Optional[int] = None
    
    class Config:
        from_attributes = True


class MedicineListResponse(BaseModel):
    """List of medicines response."""
    medicines: list[MedicineResponse]
    total: int


class LowStockAlert(BaseModel):
    """Low stock alert schema."""
    MED_ID: str
    MED_NAME: str
    MED_QTY: int
    CATEGORY: Optional[str] = None
    
    class Config:
        from_attributes = True
