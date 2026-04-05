from datetime import datetime
from enum import Enum as PyEnum

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class RecordType(str, PyEnum):
    INCOME  = "income"
    EXPENSE = "expense"


class FinancialRecord(Base):
    __tablename__ = "financial_record"

    id          = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, ForeignKey("user.id"), nullable=False, index=True)
    amount      = Column(Float, nullable=False)
    record_type = Column(String(20), nullable=False)  # "income" or "expense"
    category    = Column(String(100), nullable=False, index=True)
    date        = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    notes       = Column(String(500))
    created_at  = Column(DateTime, default=datetime.utcnow)
    updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", backref="financial_records")

    def __repr__(self):
        return f"<FinancialRecord #{self.id} | user={self.user_id} {self.record_type} ${self.amount}>"