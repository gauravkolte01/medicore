"""
Supplier Model
Maps to the existing 'suppliers' table in the pharmacy database.
"""
from sqlalchemy import Column, String, DECIMAL
from sqlalchemy.orm import relationship
from app.database import Base


class Supplier(Base):
    """Supplier model - medicine vendors."""
    __tablename__ = "suppliers"
    
    SUP_ID = Column(DECIMAL(3, 0), primary_key=True)
    SUP_NAME = Column(String(25), nullable=False)
    SUP_ADD = Column(String(30), nullable=False)
    SUP_PHNO = Column(DECIMAL(10, 0), nullable=False)
    SUP_MAIL = Column(String(40), nullable=False)
    
    # Relationships
    purchases = relationship("Purchase", back_populates="supplier")
