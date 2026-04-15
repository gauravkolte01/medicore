"""
Sales Models
Maps to the existing 'sales' and 'sales_items' tables in the pharmacy database.
"""
from sqlalchemy import Column, String, Integer, DECIMAL, Date, Time, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Sale(Base):
    """Sale model - sales transactions."""
    __tablename__ = "sales"
    
    SALE_ID = Column(Integer, primary_key=True, autoincrement=True)
    C_ID = Column(DECIMAL(6, 0), ForeignKey("customer.C_ID"), nullable=False)
    S_DATE = Column(Date, nullable=True)
    S_TIME = Column(Time, nullable=True)
    TOTAL_AMT = Column(DECIMAL(8, 2), nullable=True)
    E_ID = Column(DECIMAL(7, 0), ForeignKey("employee.E_ID"), nullable=False)
    
    # Relationships
    customer = relationship("Customer", back_populates="sales")
    employee = relationship("Employee", back_populates="sales")
    items = relationship("SaleItem", back_populates="sale", cascade="all, delete-orphan")


class SaleItem(Base):
    """Sale item model - individual items in a sale."""
    __tablename__ = "sales_items"
    
    SALE_ID = Column(Integer, ForeignKey("sales.SALE_ID"), primary_key=True)
    MED_ID = Column(DECIMAL(6, 0), ForeignKey("meds.MED_ID"), primary_key=True)
    SALE_QTY = Column(Integer, nullable=False)
    TOT_PRICE = Column(DECIMAL(8, 2), nullable=False)
    
    # Relationships
    sale = relationship("Sale", back_populates="items")
    medicine = relationship("Medicine", back_populates="sale_items")
