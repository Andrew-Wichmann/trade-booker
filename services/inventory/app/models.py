import enum
from datetime import datetime

from sqlalchemy import Column, DateTime, Enum, Integer, Numeric, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass


class InstrumentType(str, enum.Enum):
    STOCK = "stock"
    BOND = "bond"
    OPTION = "option"
    FUTURE = "future"
    COMMODITY_FUTURE = "commodity_future"
    CRYPTO_FUTURE = "crypto_future"


class Position(Base):
    __tablename__ = "positions"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(String, nullable=False, index=True)
    instrument_type = Column(Enum(InstrumentType), nullable=False)
    symbol = Column(String, nullable=False)
    quantity = Column(Numeric(precision=28, scale=8), nullable=False)
    # Instrument-specific metadata (strike, expiry, put/call, etc.)
    details = Column(JSONB, nullable=True)
    booked_at = Column(DateTime, default=datetime.utcnow, nullable=False)
