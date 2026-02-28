from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import engine, get_db
from app.models import Base, Position
from tradebooker_contracts.inventory.schemas import (
    BookRequest,
    BookResponse,
    PositionsResponse,
    RolledUpPosition,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Tradebooker - Inventory Service",
    description="Manages client financial instrument positions",
    version="0.1.0",
    lifespan=lifespan,
)


@app.post("/book", response_model=BookResponse, status_code=201)
def book_position(request: BookRequest, db: Session = Depends(get_db)):
    """
    Book an instrument into a client's position book.

    Adds the specified quantity of an instrument to the client's inventory.
    Use negative quantity to represent a short position.
    """
    position = Position(
        client_id=request.client_id,
        instrument_type=request.instrument_type,
        symbol=request.symbol,
        quantity=request.quantity,
        details=request.details,
    )
    db.add(position)
    db.commit()
    db.refresh(position)
    return position


@app.get("/positions/{client_id}", response_model=PositionsResponse)
def get_positions(
    client_id: str,
    db: Session = Depends(get_db),
    rollup: bool = Query(
        default=False, description="Aggregate net quantity per symbol"
    ),
):
    """Return positions for a client. Use ?rollup=true for net quantities per symbol."""
    if rollup:
        rows = (
            db.query(
                Position.instrument_type,
                Position.symbol,
                func.sum(Position.quantity).label("net_quantity"),
            )
            .filter(Position.client_id == client_id)
            .group_by(Position.instrument_type, Position.symbol)
            .all()
        )
        positions = [
            RolledUpPosition(
                instrument_type=r.instrument_type,
                symbol=r.symbol,
                net_quantity=r.net_quantity,
            )
            for r in rows
        ]
    else:
        positions = db.query(Position).filter(Position.client_id == client_id).all()

    return PositionsResponse(client_id=client_id, positions=positions)


@app.delete("/admin/purge", status_code=200)
def purge(db: Session = Depends(get_db)):
    """Delete all positions from the database."""
    count = db.query(Position).delete()
    db.commit()
    return {"deleted": count}


@app.get("/health")
def health():
    return {"status": "ok"}
