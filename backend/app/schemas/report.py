"""
Report Schemas
Pydantic models for report generation.
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import date
from decimal import Decimal


class SalesReportItem(BaseModel):
    """Individual sale in sales report."""
    SALE_ID: int
    S_DATE: Optional[date] = None
    customer_name: str
    employee_name: str
    TOTAL_AMT: Optional[Decimal] = None
    items_count: int


class SalesReport(BaseModel):
    """Sales report schema."""
    start_date: date
    end_date: date
    total_sales: int
    total_revenue: Decimal
    sales: List[SalesReportItem]


class InventoryReportItem(BaseModel):
    """Individual medicine in inventory report."""
    MED_ID: str
    MED_NAME: str
    CATEGORY: Optional[str] = None
    MED_QTY: int
    MED_PRICE: Decimal
    stock_value: Decimal
    is_low_stock: bool


class InventoryReport(BaseModel):
    """Inventory report schema."""
    total_medicines: int
    total_stock_value: Decimal
    low_stock_count: int
    medicines: List[InventoryReportItem]


class ExpiryReportItem(BaseModel):
    """Individual purchase in expiry report."""
    P_ID: str
    MED_ID: str
    medicine_name: str
    supplier_name: str
    P_QTY: int
    EXP_DATE: date
    days_until_expiry: int
    status: str  # 'expired', 'expiring_soon', 'ok'


class ExpiryReport(BaseModel):
    """Expiry report schema."""
    expired_count: int
    expiring_soon_count: int
    purchases: List[ExpiryReportItem]


class DashboardStats(BaseModel):
    """Dashboard statistics schema."""
    total_medicines: int
    low_stock_count: int
    expiring_soon_count: int
    today_sales: int
    today_revenue: Decimal
    total_employees: int
    total_customers: int
