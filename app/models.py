from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from .database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String, index=True) # Số hóa đơn
    symbol = Column(String) # Ký hiệu
    date = Column(DateTime) # Ngày hóa đơn
    seller_name = Column(String) # Bên bán
    seller_tax_code = Column(String) # MST Bên bán
    buyer_name = Column(String) # Bên mua
    buyer_tax_code = Column(String) # MST Bên mua
    total_amount = Column(Integer) # Tổng tiền
    tax_amount = Column(Integer) # Tiền thuế
    status = Column(String, default="new") # new, processed, error
    risk_level = Column(String, default="none") # none, warning, danger
    xml_content = Column(String) # Nội dung XML gốc
    created_at = Column(DateTime(timezone=True), server_default=func.now())
