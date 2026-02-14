from pydantic import BaseModel, Field


class MarginRequest(BaseModel):
    symbol: str = Field(..., description="Instrument symbol (e.g. AAPL, BTC-PERP)")
    quantity: float = Field(..., description="Position size (negative for short)")


class MarginResponse(BaseModel):
    symbol: str
    quantity: float
    finalMarginAmount: float
