"""
Customer Routes
CRUD operations for customers.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from decimal import Decimal
from app.database import get_db
from app.schemas.customer import (
    CustomerBase, CustomerCreate, CustomerUpdate, CustomerResponse, CustomerListResponse
)
from app.models import Customer
from app.auth import get_current_user
from app.models import Employee

router = APIRouter(prefix="/api/customers", tags=["Customers"])


@router.get("", response_model=CustomerListResponse)
async def get_all_customers(
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get all customers with optional search."""
    query = db.query(Customer)
    
    if search:
        query = query.filter(
            (Customer.C_FNAME.ilike(f"%{search}%")) |
            (Customer.C_LNAME.ilike(f"%{search}%")) |
            (Customer.C_PHNO.like(f"%{search}%"))
        )
    
    total = query.count()
    customers = query.order_by(Customer.C_FNAME).offset(skip).limit(limit).all()
    
    result = [
        CustomerResponse(
            C_ID=str(cust.C_ID),
            C_FNAME=cust.C_FNAME,
            C_LNAME=cust.C_LNAME,
            C_AGE=cust.C_AGE,
            C_SEX=cust.C_SEX,
            C_PHNO=str(cust.C_PHNO),
            C_MAIL=cust.C_MAIL,
            full_name=cust.full_name
        )
        for cust in customers
    ]
    
    return CustomerListResponse(customers=result, total=total)


@router.get("/{customer_id}")
async def get_customer(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Get customer by ID."""
    customer = db.query(Customer).filter(Customer.C_ID == Decimal(customer_id)).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return CustomerResponse(
        C_ID=str(customer.C_ID),
        C_FNAME=customer.C_FNAME,
        C_LNAME=customer.C_LNAME,
        C_AGE=customer.C_AGE,
        C_SEX=customer.C_SEX,
        C_PHNO=str(customer.C_PHNO),
        C_MAIL=customer.C_MAIL,
        full_name=customer.full_name
    )


@router.post("/quick-create", status_code=status.HTTP_201_CREATED)
async def quick_create_customer(
    customer_data: CustomerBase,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Quick create a customer with auto-generated ID (for inline creation during sales)."""
    # Check if phone already exists
    existing_phone = db.query(Customer).filter(Customer.C_PHNO == Decimal(customer_data.C_PHNO)).first()
    if existing_phone:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    # Auto-generate next customer ID
    max_id = db.query(Customer.C_ID).order_by(Customer.C_ID.desc()).first()
    next_id = Decimal(str(int(max_id[0]) + 1)) if max_id else Decimal("1")
    
    new_customer = Customer(
        C_ID=next_id,
        C_FNAME=customer_data.C_FNAME,
        C_LNAME=customer_data.C_LNAME,
        C_AGE=customer_data.C_AGE,
        C_SEX=customer_data.C_SEX,
        C_PHNO=Decimal(customer_data.C_PHNO),
        C_MAIL=customer_data.C_MAIL
    )
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    
    return {
        "message": "Customer created successfully",
        "C_ID": str(new_customer.C_ID),
        "full_name": new_customer.full_name
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_customer(
    customer_data: CustomerCreate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Create a new customer."""
    # Check if customer ID already exists
    existing = db.query(Customer).filter(Customer.C_ID == Decimal(customer_data.C_ID)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Customer ID already exists")
    
    # Check if phone already exists
    existing_phone = db.query(Customer).filter(Customer.C_PHNO == Decimal(customer_data.C_PHNO)).first()
    if existing_phone:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    new_customer = Customer(
        C_ID=Decimal(customer_data.C_ID),
        C_FNAME=customer_data.C_FNAME,
        C_LNAME=customer_data.C_LNAME,
        C_AGE=customer_data.C_AGE,
        C_SEX=customer_data.C_SEX,
        C_PHNO=Decimal(customer_data.C_PHNO),
        C_MAIL=customer_data.C_MAIL
    )
    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)
    
    return {
        "message": "Customer created successfully",
        "C_ID": str(new_customer.C_ID)
    }


@router.put("/{customer_id}")
async def update_customer(
    customer_id: str,
    customer_data: CustomerUpdate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Update a customer."""
    customer = db.query(Customer).filter(Customer.C_ID == Decimal(customer_id)).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    update_data = customer_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "C_PHNO" and value:
            setattr(customer, field, Decimal(value))
        else:
            setattr(customer, field, value)
    
    db.commit()
    db.refresh(customer)
    
    return {"message": "Customer updated successfully"}


@router.delete("/{customer_id}")
async def delete_customer(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Delete a customer."""
    customer = db.query(Customer).filter(Customer.C_ID == Decimal(customer_id)).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Check if customer has sales history
    if customer.sales:
        raise HTTPException(
            status_code=400, 
            detail="Cannot delete customer with sales history"
        )
    
    db.delete(customer)
    db.commit()
    
    return {"message": "Customer deleted successfully"}
