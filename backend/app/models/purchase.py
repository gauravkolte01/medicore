"""
Purchase Model
Maps to the existing 'purchase' table in the pharmacy database.
"""
from sqlalchemy import Column, String, Integer, DECIMAL, Date, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base
from datetime import date


class Purchase(Base):
    """Purchase model - records of medicine purchases from suppliers."""
    __tablename__ = "purchase"
    
    P_ID = Column(DECIMAL(4, 0), primary_key=True)
    MED_ID = Column(DECIMAL(6, 0), ForeignKey("meds.MED_ID"), primary_key=True)
    SUP_ID = Column(DECIMAL(3, 0), ForeignKey("suppliers.SUP_ID"), nullable=False)
    P_QTY = Column(Integer, nullable=False)
    P_COST = Column(DECIMAL(8, 2), nullable=False)
    PUR_DATE = Column(Date, nullable=False)
    MFG_DATE = Column(Date, nullable=False)
    EXP_DATE = Column(Date, nullable=False)
    
    # Relationships
    medicine = relationship("Medicine", back_populates="purchases")
    supplier = relationship("Supplier", back_populates="purchases")
    
    @property
    def is_expired(self):
        """Check if the purchase batch has expired."""
        return self.EXP_DATE < date.today()
    
    @property
    def is_expiring_soon(self):
        """Check if expiring within 6 months."""
        from datetime import timedelta
        six_months_later = date.today() + timedelta(days=180)
        return self.EXP_DATE <= six_months_later and not self.is_expired
    
    @property
    def days_until_expiry(self):
        """Get days until expiry (negative if expired)."""
        return (self.EXP_DATE - date.today()).days
