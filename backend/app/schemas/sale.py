"""
Sales Schemas
Pydantic models for sales and billing operations.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import date, time
from decimal import Decimal


class SaleItemBase(BaseModel):
    """Base sale item schema."""
    MED_ID: str
    SALE_QTY: int
    unit_price: Optional[Decimal] = None


class SaleItemCreate(SaleItemBase):
    """Schema for creating a sale item."""
    pass


class SaleItemResponse(BaseModel):
    """Sale item response schema."""
    MED_ID: str
    medicine_name: str
    SALE_QTY: int
    TOT_PRICE: Decimal
    unit_price: Decimal
    
    class Config:
        from_attributes = True


class SaleBase(BaseModel):
    """Base sale schema."""
    C_ID: str


class SaleCreate(SaleBase):
    """Schema for creating a new sale."""
    items: List[SaleItemCreate]


class SaleResponse(BaseModel):
    """Sale response schema."""
    SALE_ID: int
    C_ID: str
    customer_name: str
    S_DATE: Optional[date] = None
    S_TIME: Optional[time] = None
    TOTAL_AMT: Optional[Decimal] = None
    E_ID: str
    employee_name: str
    items: List[SaleItemResponse] = []
    
    class Config:
        from_attributes = True


class SaleListResponse(BaseModel):
    """List of sales response."""
    sales: list[SaleResponse]
    total: int


class InvoiceResponse(BaseModel):
    """Invoice/Bill response schema."""
    invoice_number: int
    sale_date: Optional[date] = None
    sale_time: Optional[time] = None
    customer_name: str
    customer_phone: str
    pharmacist_name: str
    items: List[SaleItemResponse]
    subtotal: Decimal
    total: Decimal
