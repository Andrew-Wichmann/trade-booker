from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, Field

from tradebooker_contracts.inventory.instrument_type import InstrumentType


class BookRequest(BaseModel):
    client_id: str = Field(..., description="Unique identifier for the client")
    instrument_type: InstrumentType = Field(
        ..., description="Type of financial instrument"
    )
    symbol: str = Field(
        ..., description="Instrument symbol/ticker (e.g. AAPL, BTC-PERP, ESZ4)"
    )
    quantity: Decimal = Field(
        ..., description="Number of units (negative for short positions)"
    )
    details: dict[str, Any] | None = Field(
        default=None,
        description="Instrument-specific metadata (e.g. strike, expiry, put_call for options)",
    )


class RolledUpPosition(BaseModel):
    instrument_type: InstrumentType
    symbol: str
    net_quantity: Decimal


class BookResponse(BaseModel):
    id: int
    client_id: str
    instrument_type: InstrumentType
    symbol: str
    quantity: Decimal
    details: dict[str, Any] | None
    booked_at: datetime

    model_config = {"from_attributes": True}

class PositionsResponse(BaseModel):
    client_id: str
    positions: list[BookResponse] | list[RolledUpPosition]

