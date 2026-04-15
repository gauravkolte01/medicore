"""
Employee Model
Maps to the existing 'employee' table in the pharmacy database.
"""
from sqlalchemy import Column, String, Date, Integer, DECIMAL
from sqlalchemy.orm import relationship
from app.database import Base


class Employee(Base):
    """Employee model - includes Admin, Pharmacist, Manager roles."""
    __tablename__ = "employee"
    
    E_ID = Column(DECIMAL(7, 0), primary_key=True)
    E_FNAME = Column(String(30), nullable=False)
    E_LNAME = Column(String(30), nullable=True)
    BDATE = Column(Date, nullable=False)
    E_AGE = Column(Integer, nullable=False)
    E_SEX = Column(String(6), nullable=False)
    E_TYPE = Column(String(20), nullable=False)  # Admin, Pharmacist, Manager
    E_JDATE = Column(Date, nullable=False)
    E_SAL = Column(DECIMAL(8, 2), nullable=False)
    E_PHNO = Column(DECIMAL(10, 0), nullable=False)
    E_MAIL = Column(String(40), nullable=True)
    E_ADD = Column(String(40), nullable=True)
    
    # Relationships
    admin = relationship("Admin", back_populates="employee", uselist=False)
    emplogin = relationship("Emplogin", back_populates="employee", uselist=False)
    sales = relationship("Sale", back_populates="employee")
    
    @property
    def full_name(self):
        """Get employee's full name."""
        if self.E_LNAME and self.E_LNAME != '-':
            return f"{self.E_FNAME} {self.E_LNAME}"
        return self.E_FNAME
    
    @property
    def is_admin(self):
        """Check if employee is an admin."""
        return self.E_TYPE.lower() == 'admin'
    
    @property
    def is_pharmacist(self):
        """Check if employee is a pharmacist."""
        return self.E_TYPE.lower() == 'pharmacist'
