"""
User Management Routes
Admin-only routes for managing employees/pharmacists.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from decimal import Decimal
from app.database import get_db
from app.schemas.user import (
    EmployeeCreate, EmployeeUpdate, EmployeeResponse, 
    EmployeeListResponse, PasswordChange
)
from app.models import Employee, Admin, Emplogin, Sale
from app.auth import require_admin, get_password_hash, verify_password, get_current_user

router = APIRouter(prefix="/api/users", tags=["User Management"])


@router.get("", response_model=EmployeeListResponse)
async def get_all_employees(
    employee_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Get all employees (Admin only)."""
    query = db.query(Employee)
    
    if employee_type:
        query = query.filter(Employee.E_TYPE.ilike(f"%{employee_type}%"))
    
    total = query.count()
    employees = query.offset(skip).limit(limit).all()
    
    result = []
    for emp in employees:
        # Get username
        username = None
        if emp.is_admin:
            admin = db.query(Admin).filter(Admin.ID == emp.E_ID).first()
            if admin:
                username = admin.A_USERNAME
        else:
            emplogin = db.query(Emplogin).filter(Emplogin.E_ID == emp.E_ID).first()
            if emplogin:
                username = emplogin.E_USERNAME
        
        result.append(EmployeeResponse(
            E_ID=str(emp.E_ID),
            E_FNAME=emp.E_FNAME,
            E_LNAME=emp.E_LNAME,
            BDATE=emp.BDATE,
            E_AGE=emp.E_AGE,
            E_SEX=emp.E_SEX,
            E_TYPE=emp.E_TYPE,
            E_JDATE=emp.E_JDATE,
            E_SAL=emp.E_SAL,
            E_PHNO=str(emp.E_PHNO),
            E_MAIL=emp.E_MAIL,
            E_ADD=emp.E_ADD,
            full_name=emp.full_name,
            is_admin=emp.is_admin,
            is_pharmacist=emp.is_pharmacist,
            username=username
        ))
    
    return EmployeeListResponse(employees=result, total=total)


@router.get("/{employee_id}")
async def get_employee(
    employee_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Get employee by ID (Admin only)."""
    employee = db.query(Employee).filter(Employee.E_ID == Decimal(employee_id)).first()
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Get username
    username = None
    if employee.is_admin:
        admin = db.query(Admin).filter(Admin.ID == employee.E_ID).first()
        if admin:
            username = admin.A_USERNAME
    else:
        emplogin = db.query(Emplogin).filter(Emplogin.E_ID == employee.E_ID).first()
        if emplogin:
            username = emplogin.E_USERNAME
    
    return {
        "E_ID": str(employee.E_ID),
        "E_FNAME": employee.E_FNAME,
        "E_LNAME": employee.E_LNAME,
        "BDATE": employee.BDATE,
        "E_AGE": employee.E_AGE,
        "E_SEX": employee.E_SEX,
        "E_TYPE": employee.E_TYPE,
        "E_JDATE": employee.E_JDATE,
        "E_SAL": employee.E_SAL,
        "E_PHNO": str(employee.E_PHNO),
        "E_MAIL": employee.E_MAIL,
        "E_ADD": employee.E_ADD,
        "full_name": employee.full_name,
        "is_admin": employee.is_admin,
        "is_pharmacist": employee.is_pharmacist,
        "username": username
    }


@router.post("/send-otp", status_code=status.HTTP_200_OK)
async def send_creation_otp(
    employee_data: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Send OTP to verify email before creating user (Admin only)."""
    from app.services.email_service import generate_otp, store_otp, send_account_verification_email
    
    # Validate email is provided
    if not employee_data.E_MAIL:
        raise HTTPException(status_code=400, detail="Email is required for verification")
    
    # Check if employee ID already exists
    existing = db.query(Employee).filter(Employee.E_ID == Decimal(employee_data.E_ID)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Employee ID already exists")
    
    # Check if username already exists
    existing_login = db.query(Emplogin).filter(Emplogin.E_USERNAME == employee_data.username.lower()).first()
    if existing_login:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Check if email already exists
    existing_email = db.query(Employee).filter(Employee.E_MAIL == employee_data.E_MAIL).first()
    if existing_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Generate and store OTP
    otp = generate_otp()
    store_otp(employee_data.E_MAIL.lower(), otp)
    
    # Send account verification OTP via email
    employee_name = employee_data.E_FNAME
    email_sent = send_account_verification_email(employee_data.E_MAIL, otp, employee_name)
    
    if not email_sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP email. Please check email configuration."
        )
    
    return {
        "success": True,
        "message": f"OTP has been sent to {employee_data.E_MAIL}. Please verify to complete user creation."
    }


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_employee(
    employee_data: EmployeeCreate,
    otp: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Create a new employee/pharmacist after OTP verification (Admin only)."""
    from app.services.email_service import verify_otp
    
    # Validate email and OTP
    if not employee_data.E_MAIL:
        raise HTTPException(status_code=400, detail="Email is required")
    
    if not otp:
        raise HTTPException(status_code=400, detail="OTP is required")
    
    # Verify OTP
    if not verify_otp(employee_data.E_MAIL.lower(), otp.strip()):
        raise HTTPException(status_code=400, detail="Invalid or expired OTP. Please request a new one.")
    
    # Check if employee ID already exists
    existing = db.query(Employee).filter(Employee.E_ID == Decimal(employee_data.E_ID)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Employee ID already exists")
    
    # Check if username already exists
    existing_login = db.query(Emplogin).filter(Emplogin.E_USERNAME == employee_data.username.lower()).first()
    if existing_login:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    # Create employee
    new_employee = Employee(
        E_ID=Decimal(employee_data.E_ID),
        E_FNAME=employee_data.E_FNAME,
        E_LNAME=employee_data.E_LNAME,
        BDATE=employee_data.BDATE,
        E_AGE=employee_data.E_AGE,
        E_SEX=employee_data.E_SEX,
        E_TYPE=employee_data.E_TYPE,
        E_JDATE=employee_data.E_JDATE,
        E_SAL=employee_data.E_SAL,
        E_PHNO=Decimal(employee_data.E_PHNO),
        E_MAIL=employee_data.E_MAIL,
        E_ADD=employee_data.E_ADD
    )
    db.add(new_employee)
    
    # Create login credentials
    new_login = Emplogin(
        E_ID=Decimal(employee_data.E_ID),
        E_USERNAME=employee_data.username.lower(),
        E_PASS=get_password_hash(employee_data.password)
    )
    db.add(new_login)
    
    db.commit()
    db.refresh(new_employee)
    
    return {
        "message": "Employee created successfully",
        "E_ID": str(new_employee.E_ID),
        "username": employee_data.username.lower()
    }



@router.put("/{employee_id}")
async def update_employee(
    employee_id: str,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Update an employee (Admin only)."""
    employee = db.query(Employee).filter(Employee.E_ID == Decimal(employee_id)).first()
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Update only provided fields
    update_data = employee_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "E_PHNO" and value:
            setattr(employee, field, Decimal(value))
        else:
            setattr(employee, field, value)
    
    db.commit()
    db.refresh(employee)
    
    return {"message": "Employee updated successfully"}


@router.delete("/{employee_id}")
async def delete_employee(
    employee_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Delete an employee (Admin only). Permanently removes employee and login."""
    employee = db.query(Employee).filter(Employee.E_ID == Decimal(employee_id)).first()
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Prevent deleting yourself
    if employee.E_ID == current_user.E_ID:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")
    
    # Check if employee has any sales records
    sales_count = db.query(Sale).filter(Sale.E_ID == Decimal(employee_id)).count()
    if sales_count > 0:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot delete employee with {sales_count} sales records. Remove their login access instead by contacting database admin."
        )
    
    # Remove login credentials first (foreign key constraint)
    emplogin = db.query(Emplogin).filter(Emplogin.E_ID == Decimal(employee_id)).first()
    if emplogin:
        db.delete(emplogin)
    
    # Remove the employee record
    db.delete(employee)
    
    db.commit()
    
    return {"message": "Employee deleted successfully"}


@router.post("/{employee_id}/revoke")
async def revoke_employee_access(
    employee_id: str,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(require_admin)
):
    """Revoke an employee's login access (Admin only). Keeps employee record for history."""
    employee = db.query(Employee).filter(Employee.E_ID == Decimal(employee_id)).first()
    
    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    
    # Prevent revoking yourself
    if employee.E_ID == current_user.E_ID:
        raise HTTPException(status_code=400, detail="Cannot revoke your own access")
    
    # Prevent revoking admin
    if employee.is_admin:
        raise HTTPException(status_code=400, detail="Cannot revoke admin access")
    
    # Remove login credentials only
    emplogin = db.query(Emplogin).filter(Emplogin.E_ID == Decimal(employee_id)).first()
    if not emplogin:
        raise HTTPException(status_code=400, detail="Employee login already revoked")
    
    db.delete(emplogin)
    db.commit()
    
    return {"message": "Employee access revoked successfully"}


@router.post("/{employee_id}/change-password")
async def change_password(
    employee_id: str,
    password_data: PasswordChange,
    db: Session = Depends(get_db),
    current_user: Employee = Depends(get_current_user)
):
    """Change password. Users can change their own, admins can change anyone's."""
    # Check authorization
    if str(current_user.E_ID) != employee_id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="Not authorized to change this password")
    
    # Find login record
    emplogin = db.query(Emplogin).filter(Emplogin.E_ID == Decimal(employee_id)).first()
    
    if emplogin:
        # Verify current password (for self-change)
        if str(current_user.E_ID) == employee_id:
            if not verify_password(password_data.current_password, emplogin.E_PASS):
                raise HTTPException(status_code=400, detail="Current password is incorrect")
        
        emplogin.E_PASS = get_password_hash(password_data.new_password)
        db.commit()
        return {"message": "Password changed successfully"}
    
    # Check admin table
    admin = db.query(Admin).filter(Admin.ID == Decimal(employee_id)).first()
    if admin:
        if str(current_user.E_ID) == employee_id:
            if not verify_password(password_data.current_password, admin.A_PASSWORD):
                raise HTTPException(status_code=400, detail="Current password is incorrect")
        
        admin.A_PASSWORD = get_password_hash(password_data.new_password)
        db.commit()
        return {"message": "Password changed successfully"}
    
    raise HTTPException(status_code=404, detail="Login record not found")
