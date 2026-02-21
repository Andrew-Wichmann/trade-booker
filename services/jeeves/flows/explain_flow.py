import datetime
from dataclasses import dataclass
import random
from prefect import flow
from prefect.logging import get_run_logger
from pydantic_ai.tools import AgentDepsT
from flows.models.explain_flow import AgentExplainRequest, AgentExplainResponse
from pydantic_ai import Agent, RunContext
from pydantic_ai.durable_exec.prefect import PrefectAgent
from pydantic import BaseModel
from tradebooker_contracts.inventory.schemas import BookResponse
from flows.clients.inventory import get_client_book
from flows.clients import mantis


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
    deps_type=Deps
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
    ctx.metadata['mantis'] = {"trades": trades}
    logger.info(f"Calculating margin for client {ctx.deps.client_id}")
    return sum(mantis.calculate_margin(symbol=trade.symbol, quantity=trade.quantity).finalMarginAmount for trade in trades)

@flow(persist_result=True)
async def explain_flow(req: AgentExplainRequest):
    logger = get_run_logger()
    run = await PrefectAgent(agent).run(req.message, output_type=str, deps=Deps(client_id=req.client_id), metadata={})
    logger.info(f"Finished {run.metadata}")

    resp = AgentExplainResponse(
        conversation_id=req.conversation_id,
        message=run.output,
        model_used=MODEL,
        tokens_used=10000,
    )
    logger.info(f"Hello from Prefect! tokens_used = {resp.tokens_used}")
    return resp
