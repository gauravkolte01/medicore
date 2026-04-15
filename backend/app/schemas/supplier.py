"""
Supplier Schemas
Pydantic models for supplier operations.
"""
from pydantic import BaseModel
from typing import Optional


class SupplierBase(BaseModel):
    """Base supplier schema."""
    SUP_NAME: str
    SUP_ADD: str
    SUP_PHNO: str
    SUP_MAIL: str


class SupplierCreate(SupplierBase):
    """Schema for creating a new supplier."""
    SUP_ID: str


class SupplierUpdate(BaseModel):
    """Schema for updating a supplier."""
    SUP_NAME: Optional[str] = None
    SUP_ADD: Optional[str] = None
    SUP_PHNO: Optional[str] = None
    SUP_MAIL: Optional[str] = None


class SupplierResponse(SupplierBase):
    """Supplier response schema."""
    SUP_ID: str
    
    class Config:
        from_attributes = True


class SupplierListResponse(BaseModel):
    """List of suppliers response."""
    suppliers: list[SupplierResponse]
    total: int
