from fastapi import FastAPI

from tradebooker_contracts.mantis.schemas import MarginRequest, MarginResponse

app = FastAPI(
    title="Mantis",
    description="Calculates margin requirements for a given position",
    version="0.1.0",
)


def calculate_margin(symbol: str, quantity: float) -> float:
    # Stub — real implementation will price the position and apply
    # instrument-specific margin rates
    return quantity * 100.0


@app.post("/margin", response_model=MarginResponse)
def calculate(request: MarginRequest):
    """Calculate the margin requirement for a symbol and quantity."""
    return MarginResponse(
        symbol=request.symbol,
        quantity=request.quantity,
        finalMarginAmount=calculate_margin(request.symbol, request.quantity),
    )


@app.get("/health")
def health():
    return {"status": "ok"}
