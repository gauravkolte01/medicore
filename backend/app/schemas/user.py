"""
Employee/User Schemas
Pydantic models for user management.
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date
from decimal import Decimal


class EmployeeBase(BaseModel):
    """Base employee schema."""
    E_FNAME: str
    E_LNAME: Optional[str] = None
    BDATE: date
    E_AGE: int
    E_SEX: str
    E_TYPE: str
    E_JDATE: date
    E_SAL: Decimal
    E_PHNO: str
    E_MAIL: Optional[str] = None
    E_ADD: Optional[str] = None


class EmployeeCreate(EmployeeBase):
    """Schema for creating a new employee."""
    E_ID: str
    username: str
    password: str


class EmployeeUpdate(BaseModel):
    """Schema for updating an employee."""
    E_FNAME: Optional[str] = None
    E_LNAME: Optional[str] = None
    E_AGE: Optional[int] = None
    E_SEX: Optional[str] = None
    E_SAL: Optional[Decimal] = None
    E_PHNO: Optional[str] = None
    E_MAIL: Optional[str] = None
    E_ADD: Optional[str] = None


class EmployeeResponse(EmployeeBase):
    """Employee response schema."""
    E_ID: str
    full_name: str
    is_admin: bool
    is_pharmacist: bool
    username: Optional[str] = None
    
    class Config:
        from_attributes = True


class EmployeeListResponse(BaseModel):
    """List of employees response."""
    employees: list[EmployeeResponse]
    total: int


class PasswordChange(BaseModel):
    """Password change request schema."""
    current_password: str
    new_password: str
