"""
Reports Routes
Admin-only reports for sales, inventory, and expiry.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, text
from typing import Optional
from decimal import Decimal
from datetime import date, timedelta
from app.database import get_db
from app.schemas.report import (
    SalesReport, SalesReportItem,
    InventoryReport, InventoryReportItem,
    ExpiryReport, ExpiryReportItem,
    DashboardStats
)
from app.models import Sale, SaleItem, Medicine, Purchase, Employee, Customer
from app.auth import require_admin, get_current_user

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/dashboard", response_model=DashboardStats)
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get dashboard statistics."""
    today = date.today()
    six_months_later = today + timedelta(days=180)
    
    # Total medicines
    total_medicines = db.query(Medicine).count()
    
    # Low stock count
    low_stock_count = db.query(Medicine).filter(Medicine.MED_QTY <= 50).count()
    
    # Expiring soon count
    expiring_soon_count = db.query(Purchase).filter(
        Purchase.EXP_DATE <= six_months_later,
        Purchase.EXP_DATE >= today
    ).count()
    
    # Today's sales
    today_sales_query = db.query(Sale).filter(Sale.S_DATE == today)
    today_sales = today_sales_query.count()
    today_revenue = db.query(func.coalesce(func.sum(Sale.TOTAL_AMT), 0)).filter(
        Sale.S_DATE == today
    ).scalar() or Decimal(0)
    
    # Total employees
    total_employees = db.query(Employee).count()
    
    # Total customers
    total_customers = db.query(Customer).count()
    
    return DashboardStats(
        total_medicines=total_medicines,
        low_stock_count=low_stock_count,
        expiring_soon_count=expiring_soon_count,
        today_sales=today_sales,
        today_revenue=today_revenue,
        total_employees=total_employees,
        total_customers=total_customers
    )


@router.get("/sales", response_model=SalesReport)
async def get_sales_report(
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Get sales report for date range (Admin only)."""
    if not start_date:
        start_date = date.today() - timedelta(days=30)
    if not end_date:
        end_date = date.today()
    
    # Get sales in date range
    sales = db.query(Sale).filter(
        Sale.S_DATE >= start_date,
        Sale.S_DATE <= end_date
    ).order_by(Sale.S_DATE.desc()).all()
    
    # Calculate totals
    total_revenue = sum(s.TOTAL_AMT or Decimal(0) for s in sales)
    
    # Build report items
    report_items = [
        SalesReportItem(
            SALE_ID=s.SALE_ID,
            S_DATE=s.S_DATE,
            customer_name=s.customer.full_name if s.customer else "Unknown",
            employee_name=s.employee.full_name if s.employee else "Unknown",
            TOTAL_AMT=s.TOTAL_AMT,
            items_count=len(s.items)
        )
        for s in sales
    ]
    
    return SalesReport(
        start_date=start_date,
        end_date=end_date,
        total_sales=len(sales),
        total_revenue=total_revenue,
        sales=report_items
    )


@router.get("/inventory", response_model=InventoryReport)
async def get_inventory_report(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Get inventory report (Admin only)."""
    medicines = db.query(Medicine).order_by(Medicine.MED_NAME).all()
    
    total_value = Decimal(0)
    low_stock_count = 0
    
    items = []
    for med in medicines:
        stock_value = med.MED_PRICE * med.MED_QTY
        total_value += stock_value
        
        if med.is_low_stock:
            low_stock_count += 1
        
        items.append(InventoryReportItem(
            MED_ID=str(med.MED_ID),
            MED_NAME=med.MED_NAME,
            CATEGORY=med.CATEGORY,
            MED_QTY=med.MED_QTY,
            MED_PRICE=med.MED_PRICE,
            stock_value=stock_value,
            is_low_stock=med.is_low_stock
        ))
    
    return InventoryReport(
        total_medicines=len(medicines),
        total_stock_value=total_value,
        low_stock_count=low_stock_count,
        medicines=items
    )


@router.get("/expiry", response_model=ExpiryReport)
async def get_expiry_report(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Get expiry report (Admin only)."""
    today = date.today()
    six_months_later = today + timedelta(days=180)
    
    # Get all purchases that are expired or expiring soon
    purchases = db.query(Purchase).filter(
        Purchase.EXP_DATE <= six_months_later
    ).order_by(Purchase.EXP_DATE).all()
    
    expired_count = 0
    expiring_soon_count = 0
    items = []
    
    for p in purchases:
        if p.is_expired:
            expired_count += 1
            status = "expired"
        elif p.is_expiring_soon:
            expiring_soon_count += 1
            status = "expiring_soon"
        else:
            status = "ok"
        
        items.append(ExpiryReportItem(
            P_ID=str(p.P_ID),
            MED_ID=str(p.MED_ID),
            medicine_name=p.medicine.MED_NAME if p.medicine else "Unknown",
            supplier_name=p.supplier.SUP_NAME if p.supplier else "Unknown",
            P_QTY=p.P_QTY,
            EXP_DATE=p.EXP_DATE,
            days_until_expiry=p.days_until_expiry,
            status=status
        ))
    
    return ExpiryReport(
        expired_count=expired_count,
        expiring_soon_count=expiring_soon_count,
        purchases=items
    )


@router.get("/sales-amount")
async def get_sales_amount(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Get total sales amount between dates using stored function (Admin only)."""
    try:
        result = db.execute(
            text("SELECT S_AMT(:start, :end)"),
            {"start": start_date, "end": end_date}
        )
        amount = result.scalar()
        return {"start_date": start_date, "end_date": end_date, "total_sales_amount": float(amount or 0)}
    except Exception:
        # Fallback to direct query
        total = db.query(func.sum(Sale.TOTAL_AMT)).filter(
            Sale.S_DATE >= start_date,
            Sale.S_DATE <= end_date
        ).scalar() or Decimal(0)
        return {"start_date": start_date, "end_date": end_date, "total_sales_amount": float(total)}


@router.get("/purchase-amount")
async def get_purchase_amount(
    start_date: date,
    end_date: date,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Get total purchase amount between dates using stored function (Admin only)."""
    try:
        result = db.execute(
            text("SELECT P_AMT(:start, :end)"),
            {"start": start_date, "end": end_date}
        )
        amount = result.scalar()
        return {"start_date": start_date, "end_date": end_date, "total_purchase_amount": float(amount or 0)}
    except Exception:
        # Fallback to direct query
        total = db.query(func.sum(Purchase.P_COST)).filter(
            Purchase.PUR_DATE >= start_date,
            Purchase.PUR_DATE <= end_date
        ).scalar() or Decimal(0)
        return {"start_date": start_date, "end_date": end_date, "total_purchase_amount": float(total)}
