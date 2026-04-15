"""
Medicine Routes
CRUD operations for medicines/drugs.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from decimal import Decimal
from datetime import date, timedelta
from app.database import get_db
from app.schemas.medicine import (
    MedicineCreate, MedicineUpdate, MedicineResponse, 
    MedicineListResponse, LowStockAlert
)
from app.models import Medicine, Purchase
from app.auth import get_current_user, require_pharmacist_or_admin
from app.models import Employee

router = APIRouter(prefix="/api/medicines", tags=["Medicines"])


def get_expiry_info(db: Session, med_id):
    """Get nearest expiry date and status for a medicine from its purchases."""
    # Find the nearest expiry date from non-expired purchases
    nearest = db.query(func.min(Purchase.EXP_DATE)).filter(
        Purchase.MED_ID == med_id,
        Purchase.EXP_DATE >= date.today()
    ).scalar()
    
    # If no future expiry, check for any expiry (including expired)
    if not nearest:
        nearest = db.query(func.min(Purchase.EXP_DATE)).filter(
            Purchase.MED_ID == med_id
        ).scalar()
    
    if not nearest:
        return None, None, None
    
    days_until = (nearest - date.today()).days
    
    if days_until < 0:
        status = "expired"
    elif days_until <= 180:  # 6 months
        status = "expiring_soon"
    else:
        status = "ok"
    
    return nearest, status, days_until


@router.get("", response_model=MedicineListResponse)
async def get_all_medicines(
    category: Optional[str] = None,
    search: Optional[str] = None,
    low_stock_only: bool = False,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get all medicines with optional filters."""
    query = db.query(Medicine)
    
    if category:
        query = query.filter(Medicine.CATEGORY.ilike(f"%{category}%"))
    
    if search:
        query = query.filter(
            (Medicine.MED_NAME.ilike(f"%{search}%")) |
            (Medicine.MED_ID.like(f"%{search}%"))
        )
    
    if low_stock_only:
        query = query.filter(Medicine.MED_QTY <= 50)
    
    total = query.count()
    medicines = query.order_by(Medicine.MED_NAME).offset(skip).limit(limit).all()
    
    result = []
    for med in medicines:
        nearest_expiry, expiry_status, days_until = get_expiry_info(db, med.MED_ID)
        result.append(MedicineResponse(
            MED_ID=str(med.MED_ID),
            MED_NAME=med.MED_NAME,
            MED_QTY=med.MED_QTY,
            CATEGORY=med.CATEGORY,
            MED_PRICE=med.MED_PRICE,
            LOCATION_RACK=med.LOCATION_RACK,
            is_low_stock=med.is_low_stock,
            nearest_expiry=nearest_expiry,
            expiry_status=expiry_status,
            days_until_expiry=days_until
        ))
    
    return MedicineListResponse(medicines=result, total=total)


@router.get("/low-stock", response_model=list[LowStockAlert])
async def get_low_stock_medicines(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get medicines with low stock (<=50 units)."""
    medicines = db.query(Medicine).filter(Medicine.MED_QTY <= 50).all()
    
    return [
        LowStockAlert(
            MED_ID=str(med.MED_ID),
            MED_NAME=med.MED_NAME,
            MED_QTY=med.MED_QTY,
            CATEGORY=med.CATEGORY
        )
        for med in medicines
    ]


@router.get("/categories")
async def get_categories(
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get list of unique medicine categories."""
    categories = db.query(Medicine.CATEGORY).distinct().filter(Medicine.CATEGORY.isnot(None)).all()
    return [cat[0] for cat in categories if cat[0]]


@router.get("/{medicine_id}")
async def get_medicine(
    medicine_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get medicine by ID."""
    medicine = db.query(Medicine).filter(Medicine.MED_ID == Decimal(medicine_id)).first()
    
    if not medicine:
        raise HTTPException(status_code=404, detail="Medicine not found")
    
    nearest_expiry, expiry_status, days_until = get_expiry_info(db, medicine.MED_ID)
    
    return MedicineResponse(
        MED_ID=str(medicine.MED_ID),
        MED_NAME=medicine.MED_NAME,
        MED_QTY=medicine.MED_QTY,
        CATEGORY=medicine.CATEGORY,
        MED_PRICE=medicine.MED_PRICE,
        LOCATION_RACK=medicine.LOCATION_RACK,
        is_low_stock=medicine.is_low_stock,
        nearest_expiry=nearest_expiry,
        expiry_status=expiry_status,
        days_until_expiry=days_until
    )


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_medicine(
    medicine_data: MedicineCreate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_pharmacist_or_admin)
):
    """Create a new medicine."""
    # Check if medicine ID already exists
    existing = db.query(Medicine).filter(Medicine.MED_ID == Decimal(medicine_data.MED_ID)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Medicine ID already exists")
    
    new_medicine = Medicine(
        MED_ID=Decimal(medicine_data.MED_ID),
        MED_NAME=medicine_data.MED_NAME,
        MED_QTY=medicine_data.MED_QTY,
        CATEGORY=medicine_data.CATEGORY,
        MED_PRICE=medicine_data.MED_PRICE,
        LOCATION_RACK=medicine_data.LOCATION_RACK
    )
    db.add(new_medicine)
    db.commit()
    db.refresh(new_medicine)
    
    return {
        "message": "Medicine created successfully",
        "MED_ID": str(new_medicine.MED_ID)
    }


@router.put("/{medicine_id}")
async def update_medicine(
    medicine_id: str,
    medicine_data: MedicineUpdate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_pharmacist_or_admin)
):
    """Update a medicine."""
    medicine = db.query(Medicine).filter(Medicine.MED_ID == Decimal(medicine_id)).first()
    
    if not medicine:
        raise HTTPException(status_code=404, detail="Medicine not found")
    
    update_data = medicine_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(medicine, field, value)
    
    db.commit()
    db.refresh(medicine)
    
    return {"message": "Medicine updated successfully"}


@router.delete("/{medicine_id}")
async def delete_medicine(
    medicine_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_pharmacist_or_admin)
):
    """Delete a medicine."""
    medicine = db.query(Medicine).filter(Medicine.MED_ID == Decimal(medicine_id)).first()
    
    if not medicine:
        raise HTTPException(status_code=404, detail="Medicine not found")
    
    # Check if medicine has sales history
    if medicine.sale_items:
        raise HTTPException(
            status_code=400, 
            detail="Cannot delete medicine with sales history"
        )
    
    db.delete(medicine)
    db.commit()
    
    return {"message": "Medicine deleted successfully"}
