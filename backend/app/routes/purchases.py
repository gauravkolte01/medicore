"""
Purchase/Inventory Routes
Operations for purchase management and inventory tracking.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
from decimal import Decimal
from datetime import date, timedelta
from app.database import get_db
from app.schemas.purchase import (
    PurchaseCreate, PurchaseUpdate, PurchaseResponse, 
    PurchaseListResponse, ExpiryAlert
)
from app.models import Purchase, Medicine, Supplier
from app.auth import get_current_user, require_admin
from app.models import Employee

router = APIRouter(prefix="/api/purchases", tags=["Purchases/Inventory"])


@router.get("", response_model=PurchaseListResponse)
async def get_all_purchases(
    medicine_id: Optional[str] = None,
    supplier_id: Optional[str] = None,
    expiring_only: bool = False,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get all purchases with optional filters."""
    query = db.query(Purchase)
    
    if medicine_id:
        query = query.filter(Purchase.MED_ID == Decimal(medicine_id))
    
    if supplier_id:
        query = query.filter(Purchase.SUP_ID == Decimal(supplier_id))
    
    if expiring_only:
        six_months_later = date.today() + timedelta(days=180)
        query = query.filter(Purchase.EXP_DATE <= six_months_later)
    
    total = query.count()
    purchases = query.order_by(Purchase.EXP_DATE).offset(skip).limit(limit).all()
    
    result = [
        PurchaseResponse(
            P_ID=str(p.P_ID),
            MED_ID=str(p.MED_ID),
            SUP_ID=str(p.SUP_ID),
            P_QTY=p.P_QTY,
            P_COST=p.P_COST,
            PUR_DATE=p.PUR_DATE,
            MFG_DATE=p.MFG_DATE,
            EXP_DATE=p.EXP_DATE,
            medicine_name=p.medicine.MED_NAME if p.medicine else None,
            supplier_name=p.supplier.SUP_NAME if p.supplier else None,
            is_expired=p.is_expired,
            is_expiring_soon=p.is_expiring_soon,
            days_until_expiry=p.days_until_expiry
        )
        for p in purchases
    ]
    
    return PurchaseListResponse(purchases=result, total=total)


@router.get("/expiring", response_model=list[ExpiryAlert])
async def get_expiring_medicines(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get medicines that are expired or expiring within 6 months."""
    today = date.today()
    six_months_later = today + timedelta(days=180)
    
    # Query for both expired AND expiring-soon items
    purchases = db.query(Purchase).filter(
        Purchase.EXP_DATE <= six_months_later
    ).order_by(Purchase.EXP_DATE).all()
    
    return [
        ExpiryAlert(
            P_ID=str(p.P_ID),
            MED_ID=str(p.MED_ID),
            medicine_name=p.medicine.MED_NAME if p.medicine else "Unknown",
            EXP_DATE=p.EXP_DATE,
            days_until_expiry=p.days_until_expiry,
            P_QTY=p.P_QTY,
            is_expired=p.is_expired
        )
        for p in purchases
    ]


@router.get("/{purchase_id}/{medicine_id}")
async def get_purchase(
    purchase_id: str,
    medicine_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get purchase by composite key."""
    purchase = db.query(Purchase).filter(
        Purchase.P_ID == Decimal(purchase_id),
        Purchase.MED_ID == Decimal(medicine_id)
    ).first()
    
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")
    
    return PurchaseResponse(
        P_ID=str(purchase.P_ID),
        MED_ID=str(purchase.MED_ID),
        SUP_ID=str(purchase.SUP_ID),
        P_QTY=purchase.P_QTY,
        P_COST=purchase.P_COST,
        PUR_DATE=purchase.PUR_DATE,
        MFG_DATE=purchase.MFG_DATE,
        EXP_DATE=purchase.EXP_DATE,
        medicine_name=purchase.medicine.MED_NAME if purchase.medicine else None,
        supplier_name=purchase.supplier.SUP_NAME if purchase.supplier else None,
        is_expired=purchase.is_expired,
        is_expiring_soon=purchase.is_expiring_soon,
        days_until_expiry=purchase.days_until_expiry
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_purchase(
    purchase_data: PurchaseCreate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Create a new purchase (Admin only). Triggers auto-update medicine quantity."""
    # Validate medicine exists
    medicine = db.query(Medicine).filter(Medicine.MED_ID == Decimal(purchase_data.MED_ID)).first()
    if not medicine:
        raise HTTPException(status_code=404, detail="Medicine not found")
    
    # Validate supplier exists
    supplier = db.query(Supplier).filter(Supplier.SUP_ID == Decimal(purchase_data.SUP_ID)).first()
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    
    # Check if purchase already exists
    existing = db.query(Purchase).filter(
        Purchase.P_ID == Decimal(purchase_data.P_ID),
        Purchase.MED_ID == Decimal(purchase_data.MED_ID)
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Purchase with this ID and Medicine already exists")
    
    new_purchase = Purchase(
        P_ID=Decimal(purchase_data.P_ID),
        MED_ID=Decimal(purchase_data.MED_ID),
        SUP_ID=Decimal(purchase_data.SUP_ID),
        P_QTY=purchase_data.P_QTY,
        P_COST=purchase_data.P_COST,
        PUR_DATE=purchase_data.PUR_DATE,
        MFG_DATE=purchase_data.MFG_DATE,
        EXP_DATE=purchase_data.EXP_DATE
    )
    
    db.add(new_purchase)
    db.commit()  # Trigger will update medicine quantity
    db.refresh(new_purchase)
    
    return {
        "message": "Purchase recorded successfully. Medicine quantity updated.",
        "P_ID": str(new_purchase.P_ID)
    }


@router.delete("/{purchase_id}/{medicine_id}")
async def delete_purchase(
    purchase_id: str,
    medicine_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Delete a purchase (Admin only). Triggers auto-update medicine quantity."""
    purchase = db.query(Purchase).filter(
        Purchase.P_ID == Decimal(purchase_id),
        Purchase.MED_ID == Decimal(medicine_id)
    ).first()
    
    if not purchase:
        raise HTTPException(status_code=404, detail="Purchase not found")
    
    db.delete(purchase)
    db.commit()  # Trigger will update medicine quantity
    
    return {"message": "Purchase deleted successfully. Medicine quantity updated."}
