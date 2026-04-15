"""
Password Utility Functions
Handles password hashing and verification.
"""
from passlib.context import CryptContext

# Password hashing context using bcrypt
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a plain password against a hashed password.
    Also supports legacy plaintext passwords for migration.
    """
    # Check if it's a bcrypt hash (starts with $2)
    if hashed_password.startswith("$2"):
        return pwd_context.verify(plain_password, hashed_password)
    # Legacy: plaintext comparison (existing database has plaintext passwords)
    return plain_password == hashed_password


def get_password_hash(password: str) -> str:
    """Hash a password using bcrypt."""
    return pwd_context.hash(password)
