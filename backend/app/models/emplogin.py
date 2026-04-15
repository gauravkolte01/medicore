"""
Emplogin Model
Maps to the existing 'emplogin' table in the pharmacy database.
"""
from sqlalchemy import Column, String, DECIMAL, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Emplogin(Base):
    """Employee login credentials - for pharmacists and other staff."""
    __tablename__ = "emplogin"
    
    E_USERNAME = Column(String(20), primary_key=True)
    E_ID = Column(DECIMAL(7, 0), ForeignKey("employee.E_ID"), nullable=False)
    E_PASS = Column(String(255), nullable=False)  # Will store hashed passwords
    
    # Relationships
    employee = relationship("Employee", back_populates="emplogin")
