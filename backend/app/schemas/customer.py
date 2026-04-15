"""
Customer Schemas
Pydantic models for customer operations.
"""
from pydantic import BaseModel
from typing import Optional


class CustomerBase(BaseModel):
    """Base customer schema."""
    C_FNAME: str
    C_LNAME: Optional[str] = None
    C_AGE: int
    C_SEX: str
    C_PHNO: str
    C_MAIL: Optional[str] = None


class CustomerCreate(CustomerBase):
    """Schema for creating a new customer."""
    C_ID: str


class CustomerUpdate(BaseModel):
    """Schema for updating a customer."""
    C_FNAME: Optional[str] = None
    C_LNAME: Optional[str] = None
    C_AGE: Optional[int] = None
    C_SEX: Optional[str] = None
    C_PHNO: Optional[str] = None
    C_MAIL: Optional[str] = None


class CustomerResponse(CustomerBase):
    """Customer response schema."""
    C_ID: str
    full_name: str
    
    class Config:
        from_attributes = True


class CustomerListResponse(BaseModel):
    """List of customers response."""
    customers: list[CustomerResponse]
    total: int
