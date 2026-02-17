from pydantic import BaseModel


class AgentExplainRequest(BaseModel):
    client_id: str
    conversation_id: int
    message: str


class AgentExplainResponse(BaseModel):
    conversation_id: int
    message: str
    tokens_used: int
    model_used: str
