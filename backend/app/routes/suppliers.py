"""
Supplier Routes
CRUD operations for suppliers.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from decimal import Decimal
from app.database import get_db
from app.schemas.supplier import (
    SupplierCreate, SupplierUpdate, SupplierResponse, SupplierListResponse
)
from app.models import Supplier
from app.auth import get_current_user, require_admin
from app.models import Employee

router = APIRouter(prefix="/api/suppliers", tags=["Suppliers"])


@router.get("", response_model=SupplierListResponse)
async def get_all_suppliers(
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get all suppliers."""
    query = db.query(Supplier)
    
    if search:
        query = query.filter(
            (Supplier.SUP_NAME.ilike(f"%{search}%")) |
            (Supplier.SUP_ADD.ilike(f"%{search}%"))
        )
    
    total = query.count()
    suppliers = query.order_by(Supplier.SUP_NAME).offset(skip).limit(limit).all()
    
    result = [
        SupplierResponse(
            SUP_ID=str(sup.SUP_ID),
            SUP_NAME=sup.SUP_NAME,
            SUP_ADD=sup.SUP_ADD,
            SUP_PHNO=str(sup.SUP_PHNO),
            SUP_MAIL=sup.SUP_MAIL
        )
        for sup in suppliers
    ]
    
    return SupplierListResponse(suppliers=result, total=total)


@router.get("/{supplier_id}")
async def get_supplier(
    supplier_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get supplier by ID."""
    supplier = db.query(Supplier).filter(Supplier.SUP_ID == Decimal(supplier_id)).first()
    
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    
    return SupplierResponse(
        SUP_ID=str(supplier.SUP_ID),
        SUP_NAME=supplier.SUP_NAME,
        SUP_ADD=supplier.SUP_ADD,
        SUP_PHNO=str(supplier.SUP_PHNO),
        SUP_MAIL=supplier.SUP_MAIL
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_supplier(
    supplier_data: SupplierCreate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Create a new supplier (Admin only)."""
    existing = db.query(Supplier).filter(Supplier.SUP_ID == Decimal(supplier_data.SUP_ID)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Supplier ID already exists")
    
    new_supplier = Supplier(
        SUP_ID=Decimal(supplier_data.SUP_ID),
        SUP_NAME=supplier_data.SUP_NAME,
        SUP_ADD=supplier_data.SUP_ADD,
        SUP_PHNO=Decimal(supplier_data.SUP_PHNO),
        SUP_MAIL=supplier_data.SUP_MAIL
    )
    db.add(new_supplier)
    db.commit()
    db.refresh(new_supplier)
    
    return {
        "message": "Supplier created successfully",
        "SUP_ID": str(new_supplier.SUP_ID)
    }


@router.put("/{supplier_id}")
async def update_supplier(
    supplier_id: str,
    supplier_data: SupplierUpdate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Update a supplier (Admin only)."""
    supplier = db.query(Supplier).filter(Supplier.SUP_ID == Decimal(supplier_id)).first()
    
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    
    update_data = supplier_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "SUP_PHNO" and value:
            setattr(supplier, field, Decimal(value))
        else:
            setattr(supplier, field, value)
    
    db.commit()
    db.refresh(supplier)
    
    return {"message": "Supplier updated successfully"}


@router.delete("/{supplier_id}")
async def delete_supplier(
    supplier_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Delete a supplier (Admin only)."""
    supplier = db.query(Supplier).filter(Supplier.SUP_ID == Decimal(supplier_id)).first()
    
    if not supplier:
        raise HTTPException(status_code=404, detail="Supplier not found")
    
    if supplier.purchases:
        raise HTTPException(
            status_code=400,
            detail="Cannot delete supplier with purchase history"
        )
    
    db.delete(supplier)
    db.commit()
    
    return {"message": "Supplier deleted successfully"}
