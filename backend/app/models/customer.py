"""
Customer Model
Maps to the existing 'customer' table in the pharmacy database.
"""
from sqlalchemy import Column, String, Integer, DECIMAL
from sqlalchemy.orm import relationship
from app.database import Base


class Customer(Base):
    """Customer model - people who purchase medicines."""
    __tablename__ = "customer"
    
    C_ID = Column(DECIMAL(6, 0), primary_key=True)
    C_FNAME = Column(String(30), nullable=False)
    C_LNAME = Column(String(30), nullable=True)
    C_AGE = Column(Integer, nullable=False)
    C_SEX = Column(String(6), nullable=False)
    C_PHNO = Column(DECIMAL(10, 0), nullable=False, unique=True)
    C_MAIL = Column(String(40), nullable=True, unique=True)
    
    # Relationships
    sales = relationship("Sale", back_populates="customer")
    
    @property
    def full_name(self):
        """Get customer's full name."""
        if self.C_LNAME:
            return f"{self.C_FNAME} {self.C_LNAME}"
        return self.C_FNAME
