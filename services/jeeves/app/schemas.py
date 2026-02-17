from typing import Optional
from pydantic import BaseModel


class ExplainRequest(BaseModel):
    client_id: str
    conversation_id: Optional[int] = None  # Optional when starting a converstation
    message: str


class ExplainResponse(BaseModel):
    conversation_id: int
    message: str
