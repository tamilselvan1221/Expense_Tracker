from sqlalchemy import Column, Integer, String, Float, Date, DateTime
from core.database import Base
import datetime

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    date = Column(Date)
    merchant = Column(String)
    amount = Column(Float)
    category = Column(String)
    type = Column(String) # debit/credit
    raw_text = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
