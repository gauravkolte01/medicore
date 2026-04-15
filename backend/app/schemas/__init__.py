"""
Schemas Package
Exports all Pydantic schemas.
"""
from app.schemas.auth import LoginRequest, Token, TokenData
from app.schemas.user import (
    EmployeeBase, EmployeeCreate, EmployeeUpdate, 
    EmployeeResponse, EmployeeListResponse, PasswordChange
)
from app.schemas.medicine import (
    MedicineBase, MedicineCreate, MedicineUpdate,
    MedicineResponse, MedicineListResponse, LowStockAlert
)
from app.schemas.customer import (
    CustomerBase, CustomerCreate, CustomerUpdate,
    CustomerResponse, CustomerListResponse
)
from app.schemas.supplier import (
    SupplierBase, SupplierCreate, SupplierUpdate,
    SupplierResponse, SupplierListResponse
)
from app.schemas.purchase import (
    PurchaseBase, PurchaseCreate, PurchaseUpdate,
    PurchaseResponse, PurchaseListResponse, ExpiryAlert
)
from app.schemas.sale import (
    SaleItemBase, SaleItemCreate, SaleItemResponse,
    SaleBase, SaleCreate, SaleResponse, SaleListResponse,
    InvoiceResponse
)
from app.schemas.report import (
    SalesReport, SalesReportItem,
    InventoryReport, InventoryReportItem,
    ExpiryReport, ExpiryReportItem,
    DashboardStats
)

__all__ = [
    # Auth
    "LoginRequest", "Token", "TokenData",
    # User
    "EmployeeBase", "EmployeeCreate", "EmployeeUpdate",
    "EmployeeResponse", "EmployeeListResponse", "PasswordChange",
    # Medicine
    "MedicineBase", "MedicineCreate", "MedicineUpdate",
    "MedicineResponse", "MedicineListResponse", "LowStockAlert",
    # Customer
    "CustomerBase", "CustomerCreate", "CustomerUpdate",
    "CustomerResponse", "CustomerListResponse",
    # Supplier
    "SupplierBase", "SupplierCreate", "SupplierUpdate",
    "SupplierResponse", "SupplierListResponse",
    # Purchase
    "PurchaseBase", "PurchaseCreate", "PurchaseUpdate",
    "PurchaseResponse", "PurchaseListResponse", "ExpiryAlert",
    # Sale
    "SaleItemBase", "SaleItemCreate", "SaleItemResponse",
    "SaleBase", "SaleCreate", "SaleResponse", "SaleListResponse",
    "InvoiceResponse",
    # Report
    "SalesReport", "SalesReportItem",
    "InventoryReport", "InventoryReportItem",
    "ExpiryReport", "ExpiryReportItem",
    "DashboardStats"
]
