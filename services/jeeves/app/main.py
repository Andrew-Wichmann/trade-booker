from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.models import Base
from app.database import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(description="Jeeves is a chat app that helps clients understand their margin requirements", lifespan=lifespan)

@app.get("/healthcheck")
def healthcheck():
    return {"hello": "world"}
