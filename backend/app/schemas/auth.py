"""
Authentication Schemas
Pydantic models for authentication requests and responses.
"""
from pydantic import BaseModel
from typing import Optional


class LoginRequest(BaseModel):
    """Login request schema."""
    username: str
    password: str


class Token(BaseModel):
    """Token response schema."""
    access_token: str
    token_type: str = "bearer"
    user_type: str
    user_id: str
    full_name: str


class TokenData(BaseModel):
    """Token payload data schema."""
    username: Optional[str] = None
    user_type: Optional[str] = None
