"""
Sales/Billing Routes
Operations for sales and invoice management.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
from decimal import Decimal
from datetime import date, datetime
from app.database import get_db
from app.schemas.sale import (
    SaleCreate, SaleResponse, SaleListResponse, 
    SaleItemResponse, InvoiceResponse
)
from app.models import Sale, SaleItem, Medicine, Customer, Employee
from app.auth import get_current_user

router = APIRouter(prefix="/api/sales", tags=["Sales/Billing"])


@router.get("", response_model=SaleListResponse)
async def get_all_sales(
    customer_id: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get all sales with optional filters."""
    query = db.query(Sale)
    
    if customer_id:
        query = query.filter(Sale.C_ID == Decimal(customer_id))
    
    if start_date:
        query = query.filter(Sale.S_DATE >= start_date)
    
    if end_date:
        query = query.filter(Sale.S_DATE <= end_date)
    
    # If pharmacist, only show their own sales
    if current_user.is_pharmacist and not current_user.is_admin:
        query = query.filter(Sale.E_ID == current_user.E_ID)
    
    total = query.count()
    sales = query.order_by(Sale.SALE_ID.desc()).offset(skip).limit(limit).all()
    
    result = []
    for sale in sales:
        items = [
            SaleItemResponse(
                MED_ID=str(item.MED_ID),
                medicine_name=item.medicine.MED_NAME if item.medicine else "Unknown",
                SALE_QTY=item.SALE_QTY,
                TOT_PRICE=item.TOT_PRICE,
                unit_price=item.TOT_PRICE / item.SALE_QTY if item.SALE_QTY > 0 else Decimal(0)
            )
            for item in sale.items
        ]
        
        result.append(SaleResponse(
            SALE_ID=sale.SALE_ID,
            C_ID=str(sale.C_ID),
            customer_name=sale.customer.full_name if sale.customer else "Unknown",
            S_DATE=sale.S_DATE,
            S_TIME=sale.S_TIME,
            TOTAL_AMT=sale.TOTAL_AMT,
            E_ID=str(sale.E_ID),
            employee_name=sale.employee.full_name if sale.employee else "Unknown",
            items=items
        ))
    
    return SaleListResponse(sales=result, total=total)


@router.get("/{sale_id}")
async def get_sale(
    sale_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get sale by ID."""
    sale = db.query(Sale).filter(Sale.SALE_ID == sale_id).first()
    
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    
    items = [
        SaleItemResponse(
            MED_ID=str(item.MED_ID),
            medicine_name=item.medicine.MED_NAME if item.medicine else "Unknown",
            SALE_QTY=item.SALE_QTY,
            TOT_PRICE=item.TOT_PRICE,
            unit_price=item.TOT_PRICE / item.SALE_QTY if item.SALE_QTY > 0 else Decimal(0)
        )
        for item in sale.items
    ]
    
    return SaleResponse(
        SALE_ID=sale.SALE_ID,
        C_ID=str(sale.C_ID),
        customer_name=sale.customer.full_name if sale.customer else "Unknown",
        S_DATE=sale.S_DATE,
        S_TIME=sale.S_TIME,
        TOTAL_AMT=sale.TOTAL_AMT,
        E_ID=str(sale.E_ID),
        employee_name=sale.employee.full_name if sale.employee else "Unknown",
        items=items
    )


@router.get("/{sale_id}/invoice", response_model=InvoiceResponse)
async def get_invoice(
    sale_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get invoice/bill for a sale."""
    sale = db.query(Sale).filter(Sale.SALE_ID == sale_id).first()
    
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    
    items = [
        SaleItemResponse(
            MED_ID=str(item.MED_ID),
            medicine_name=item.medicine.MED_NAME if item.medicine else "Unknown",
            SALE_QTY=item.SALE_QTY,
            TOT_PRICE=item.TOT_PRICE,
            unit_price=item.TOT_PRICE / item.SALE_QTY if item.SALE_QTY > 0 else Decimal(0)
        )
        for item in sale.items
    ]
    
    subtotal = sum(item.TOT_PRICE for item in items)
    
    return InvoiceResponse(
        invoice_number=sale.SALE_ID,
        sale_date=sale.S_DATE,
        sale_time=sale.S_TIME,
        customer_name=sale.customer.full_name if sale.customer else "Unknown",
        customer_phone=str(sale.customer.C_PHNO) if sale.customer else "",
        pharmacist_name=sale.employee.full_name if sale.employee else "Unknown",
        items=items,
        subtotal=subtotal,
        total=sale.TOTAL_AMT or subtotal
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_sale(
    sale_data: SaleCreate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Create a new sale/invoice."""
    # Validate customer exists
    customer = db.query(Customer).filter(Customer.C_ID == Decimal(sale_data.C_ID)).first()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Validate all medicines and check stock
    for item in sale_data.items:
        medicine = db.query(Medicine).filter(Medicine.MED_ID == Decimal(item.MED_ID)).first()
        if not medicine:
            raise HTTPException(
                status_code=404, 
                detail=f"Medicine {item.MED_ID} not found"
            )
        if medicine.MED_QTY < item.SALE_QTY:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for {medicine.MED_NAME}. Available: {medicine.MED_QTY}"
            )
    
    # Create sale record
    new_sale = Sale(
        C_ID=Decimal(sale_data.C_ID),
        E_ID=current_user.E_ID,
        S_DATE=date.today(),
        S_TIME=datetime.now().time()
    )
    db.add(new_sale)
    db.flush()  # Get the SALE_ID
    
    # Create sale items (triggers will update medicine stock)
    total_amount = Decimal(0)
    for item in sale_data.items:
        medicine = db.query(Medicine).filter(Medicine.MED_ID == Decimal(item.MED_ID)).first()
        item_total = medicine.MED_PRICE * item.SALE_QTY
        total_amount += item_total
        
        sale_item = SaleItem(
            SALE_ID=new_sale.SALE_ID,
            MED_ID=Decimal(item.MED_ID),
            SALE_QTY=item.SALE_QTY,
            TOT_PRICE=item_total
        )
        db.add(sale_item)
    
    # Update total amount
    new_sale.TOTAL_AMT = total_amount
    
    db.commit()
    db.refresh(new_sale)
    
    return {
        "message": "Sale created successfully",
        "SALE_ID": new_sale.SALE_ID,
        "TOTAL_AMT": float(total_amount)
    }


@router.delete("/{sale_id}")
async def delete_sale(
    sale_id: int,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Delete a sale and restore stock (Admin or sale creator only)."""
    sale = db.query(Sale).filter(Sale.SALE_ID == sale_id).first()
    
    if not sale:
        raise HTTPException(status_code=404, detail="Sale not found")
    
    # Only admin or the pharmacist who made the sale can delete
    if not current_user.is_admin and sale.E_ID != current_user.E_ID:
        raise HTTPException(status_code=403, detail="Not authorized to delete this sale")
    
    # The SALE_ID_DELETE trigger will handle deleting items and restoring stock
    db.delete(sale)
    db.commit()
    
    return {"message": "Sale deleted and stock restored"}
