"""
Purchase Schemas
Pydantic models for purchase/inventory operations.
"""
from pydantic import BaseModel
from typing import Optional
from datetime import date
from decimal import Decimal


class PurchaseBase(BaseModel):
    """Base purchase schema."""
    MED_ID: str
    SUP_ID: str
    P_QTY: int
    P_COST: Decimal
    PUR_DATE: date
    MFG_DATE: date
    EXP_DATE: date


class PurchaseCreate(PurchaseBase):
    """Schema for creating a new purchase."""
    P_ID: str


class PurchaseUpdate(BaseModel):
    """Schema for updating a purchase."""
    P_QTY: Optional[int] = None
    P_COST: Optional[Decimal] = None
    EXP_DATE: Optional[date] = None


class PurchaseResponse(PurchaseBase):
    """Purchase response schema."""
    P_ID: str
    medicine_name: Optional[str] = None
    supplier_name: Optional[str] = None
    is_expired: bool
    is_expiring_soon: bool
    days_until_expiry: int
    
    class Config:
        from_attributes = True


class PurchaseListResponse(BaseModel):
    """List of purchases response."""
    purchases: list[PurchaseResponse]
    total: int


class ExpiryAlert(BaseModel):
    """Expiry alert schema."""
    P_ID: str
    MED_ID: str
    medicine_name: str
    EXP_DATE: date
    days_until_expiry: int
    P_QTY: int
    is_expired: bool
