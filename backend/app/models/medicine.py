"""
Medicine Model
Maps to the existing 'meds' table in the pharmacy database.
"""
from sqlalchemy import Column, String, Integer, DECIMAL
from sqlalchemy.orm import relationship
from app.database import Base


class Medicine(Base):
    """Medicine/Drug model - inventory items."""
    __tablename__ = "meds"
    
    MED_ID = Column(DECIMAL(6, 0), primary_key=True)
    MED_NAME = Column(String(50), nullable=False)
    MED_QTY = Column(Integer, nullable=False, default=0)
    CATEGORY = Column(String(20), nullable=True)
    MED_PRICE = Column(DECIMAL(6, 2), nullable=False)
    LOCATION_RACK = Column(String(30), nullable=True)
    
    # Relationships
    purchases = relationship("Purchase", back_populates="medicine")
    sale_items = relationship("SaleItem", back_populates="medicine")
    
    @property
    def is_low_stock(self):
        """Check if medicine is low on stock (<=50 units)."""
        return self.MED_QTY <= 50
