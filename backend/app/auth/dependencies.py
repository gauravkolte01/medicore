"""
Authentication Dependencies
FastAPI dependencies for protected routes and role-based access.
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth.jwt import decode_token
from app.models import Employee, Admin, Emplogin
from decimal import Decimal

# OAuth2 scheme for token extraction
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Employee:
    """
    Get the current authenticated user from JWT token.
    
    Raises:
        HTTPException: If token is invalid or user not found
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_token(token)
    if payload is None:
        raise credentials_exception
    
    username: str = payload.get("sub")
    user_type: str = payload.get("type")
    
    if username is None:
        raise credentials_exception
    
    # Find the employee based on user type
    if user_type == "admin":
        admin = db.query(Admin).filter(Admin.A_USERNAME == username).first()
        if admin is None:
            raise credentials_exception
        employee = admin.employee
    else:
        emplogin = db.query(Emplogin).filter(Emplogin.E_USERNAME == username).first()
        if emplogin is None:
            raise credentials_exception
        employee = emplogin.employee
    
    if employee is None:
        raise credentials_exception
    
    return employee


async def get_current_active_user(
    current_user: Employee = Depends(get_current_user)
) -> Employee:
    """Ensure the current user is active (placeholder for future use)."""
    return current_user


def require_admin(
    current_user: Employee = Depends(get_current_user)
) -> Employee:
    """
    Dependency that requires the user to be an admin.
    
    Raises:
        HTTPException: If user is not an admin
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def require_pharmacist_or_admin(
    current_user: Employee = Depends(get_current_user)
) -> Employee:
    """
    Dependency that requires the user to be a pharmacist or admin.
    
    Raises:
        HTTPException: If user is neither pharmacist nor admin
    """
    if not (current_user.is_pharmacist or current_user.is_admin):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Pharmacist or Admin access required"
        )
    return current_user
