"""
Authentication Routes
Handles user login and token management.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import LoginRequest, Token
from app.schemas.user import EmployeeResponse
from app.models import Employee, Admin, Emplogin
from app.auth import verify_password, create_access_token, get_current_user
from decimal import Decimal

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Authenticate user and return JWT token.
    Supports both admin and employee (pharmacist) login.
    """
    username = form_data.username.lower()
    password = form_data.password
    
    # Try admin login first
    admin = db.query(Admin).filter(Admin.A_USERNAME == username).first()
    if admin:
        if verify_password(password, admin.A_PASSWORD):
            employee = admin.employee
            access_token = create_access_token(
                data={"sub": username, "type": "admin", "e_id": str(employee.E_ID)}
            )
            return Token(
                access_token=access_token,
                token_type="bearer",
                user_type="admin",
                user_id=str(employee.E_ID),
                full_name=employee.full_name
            )
    
    # Try employee login
    emplogin = db.query(Emplogin).filter(Emplogin.E_USERNAME == username).first()
    if emplogin:
        if verify_password(password, emplogin.E_PASS):
            employee = emplogin.employee
            user_type = employee.E_TYPE.lower()
            access_token = create_access_token(
                data={"sub": username, "type": user_type, "e_id": str(employee.E_ID)}
            )
            return Token(
                access_token=access_token,
                token_type="bearer",
                user_type=user_type,
                user_id=str(employee.E_ID),
                full_name=employee.full_name
            )
    
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password",
        headers={"WWW-Authenticate": "Bearer"},
    )


@router.get("/me")
async def get_current_user_info(
    current_user: Employee = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current authenticated user information."""
    # Get username from login table
    username = None
    if current_user.is_admin:
        admin = db.query(Admin).filter(Admin.ID == current_user.E_ID).first()
        if admin:
            username = admin.A_USERNAME
    else:
        emplogin = db.query(Emplogin).filter(Emplogin.E_ID == current_user.E_ID).first()
        if emplogin:
            username = emplogin.E_USERNAME
    
    return {
        "E_ID": str(current_user.E_ID),
        "E_FNAME": current_user.E_FNAME,
        "E_LNAME": current_user.E_LNAME,
        "full_name": current_user.full_name,
        "E_TYPE": current_user.E_TYPE,
        "E_MAIL": current_user.E_MAIL,
        "E_PHNO": str(current_user.E_PHNO),
        "is_admin": current_user.is_admin,
        "is_pharmacist": current_user.is_pharmacist,
        "username": username
    }


@router.post("/forgot-password")
async def forgot_password(
    email: str,
    db: Session = Depends(get_db)
):
    """
    Handle forgot password request.
    Sends OTP to the user's registered email address.
    """
    from app.services.email_service import generate_otp, store_otp, send_otp_email
    from app.models import Employee
    
    email = email.lower().strip()
    
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email is required"
        )
    
    # Find employee by email
    employee = db.query(Employee).filter(Employee.E_MAIL == email).first()
    
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email not found. Please check your email and try again."
        )
    
    # Check if user has login credentials (admin or employee)
    admin = db.query(Admin).filter(Admin.ID == employee.E_ID).first()
    emplogin = db.query(Emplogin).filter(Emplogin.E_ID == employee.E_ID).first()
    
    if not admin and not emplogin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No login credentials found for this email."
        )
    
    # Generate and store OTP
    otp = generate_otp()
    store_otp(email, otp)
    
    # Send OTP via email
    email_sent = send_otp_email(email, otp)
    
    if not email_sent:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP email. Please try again later."
        )
    
    return {
        "success": True,
        "message": f"OTP has been sent to {email}. Please check your inbox.",
        "employee_name": employee.full_name
    }


@router.post("/reset-password")
async def reset_password(
    email: str,
    otp: str,
    new_password: str,
    db: Session = Depends(get_db)
):
    """
    Reset password after OTP verification.
    Verifies OTP and updates the user's password.
    """
    from app.services.email_service import verify_otp
    from app.auth import get_password_hash
    from app.models import Employee
    
    email = email.lower().strip()
    otp = otp.strip()
    
    if not email or not otp or not new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email, OTP, and new password are required"
        )
    
    if len(new_password) < 6:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 6 characters long"
        )
    
    # Verify OTP
    if not verify_otp(email, otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired OTP. Please request a new one."
        )
    
    # Find employee by email
    employee = db.query(Employee).filter(Employee.E_MAIL == email).first()
    
    if not employee:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Email not found."
        )
    
    # Update password for admin or employee
    admin = db.query(Admin).filter(Admin.ID == employee.E_ID).first()
    emplogin = db.query(Emplogin).filter(Emplogin.E_ID == employee.E_ID).first()
    
    hashed_password = get_password_hash(new_password)
    
    if admin:
        admin.A_PASSWORD = hashed_password
    
    if emplogin:
        emplogin.E_PASS = hashed_password
    
    db.commit()
    
    return {
        "success": True,
        "message": "Password has been reset successfully. You can now login with your new password."
    }
