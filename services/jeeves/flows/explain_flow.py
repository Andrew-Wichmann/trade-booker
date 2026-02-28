import datetime
from dataclasses import dataclass
import random
from prefect import client, flow, task
from prefect.cache_policies import NO_CACHE
from prefect.logging import get_run_logger
from pydantic import TypeAdapter
from pydantic_ai.messages import ModelMessage
from pydantic_ai.tools import AgentDepsT
from sqlalchemy.engine import Connection
from sqlalchemy.orm import Session
from flows.models.explain_flow import AgentExplainRequest, AgentExplainResponse
from pydantic_ai import Agent, RunContext
from pydantic_ai.durable_exec.prefect import PrefectAgent
from pydantic import BaseModel
from tradebooker_contracts.inventory.schemas import BookResponse
from flows.clients.inventory import get_client_book
from flows.clients import mantis
from app.models import Conversation, Message
from app.database import get_db_cm


adapter = TypeAdapter(ModelMessage)


class BookedTrade(BaseModel):
    symbol: str
    quantity: float
    timestamp: datetime.datetime


@dataclass
class Deps:
    client_id: str


MODEL = "anthropic:claude-haiku-4-5"
agent = Agent(
    model=MODEL,
    instructions="You are an agent responsible for explaining the margin requirements for prime customers of a large financial institution",
    name="jeeves",
    deps_type=Deps,
)


@agent.tool
def get_recently_booked_trades(ctx: RunContext[Deps]) -> list[BookResponse]:
    """Return the clients recently booked trades"""
    logger = get_run_logger()
    logger.info(f"Retrieving recently booked trades for client {ctx.deps.client_id}")
    return get_client_book(client_id=ctx.deps.client_id)


@agent.tool
def calculate_margin(ctx: RunContext[Deps], trades: list[BookedTrade]) -> float:
    """Calculate the margin requirement for the given trades"""
    logger = get_run_logger()
    if ctx.metadata is None:
        ctx.metadata = {}
    ctx.metadata["mantis"] = {"trades": trades}
    logger.info(f"Calculating margin for client {ctx.deps.client_id}")
    return sum(
        mantis.calculate_margin(
            symbol=trade.symbol, quantity=trade.quantity
        ).finalMarginAmount
        for trade in trades
    )


@task(cache_policy=NO_CACHE)
def start_conversation(db: Session, client_id: str) -> Conversation:
    conversation = Conversation(client_id=client_id)
    db.add(conversation)
    db.commit()
    return conversation


@task(cache_policy=NO_CACHE)
def get_conversation(db: Session, conversation_id: int) -> list[ModelMessage]:
    conversation = (
        db.query(Message).filter(Message.conversation_id == conversation_id).all()
    )
    if conversation is None:
        return []
    return [adapter.validate_python(m.content) for m in conversation]


@task(cache_policy=NO_CACHE)
def save_conversation(
    db: Session, conversation_id: int, conversation: list[ModelMessage]
):
    for message in conversation:
        db.add(
            Message(
                conversation_id=conversation_id,
                content=adapter.dump_python(message, mode="json"),
            )
        )
    db.commit()


@flow(persist_result=True)
async def explain_flow(req: AgentExplainRequest):
    logger = get_run_logger()
    with get_db_cm() as db:
        if req.conversation_id:
            conversation_id = req.conversation_id
        else:
            conversation_id = start_conversation(db, req.client_id).id
        conversation = get_conversation(db, conversation_id) # type: ignore
        run = await PrefectAgent(agent).run(
            req.message,
            message_history=conversation,
            output_type=str,
            deps=Deps(client_id=req.client_id),
            metadata={},
        )

        resp = AgentExplainResponse(
            conversation_id=conversation_id, # type: ignore
            message=run.output,
            model_used=MODEL,
            tokens_used=10000,
        )
        save_conversation(db, conversation_id, run.all_messages()) # type: ignore
        logger.info(f"Finished {run.metadata}")
    return resp
