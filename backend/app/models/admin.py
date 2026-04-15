"""
Admin Model
Maps to the existing 'admin' table in the pharmacy database.
"""
from sqlalchemy import Column, String, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Admin(Base):
    """Admin login credentials - linked to employee table."""
    __tablename__ = "admin"
    
    A_USERNAME = Column(String(50), primary_key=True)
    ID = Column(DECIMAL(7, 0), ForeignKey("employee.E_ID"), nullable=False)
    A_PASSWORD = Column(String(255), nullable=False)  # Will store hashed passwords
    
    # Relationships
    employee = relationship("Employee", back_populates="admin")
