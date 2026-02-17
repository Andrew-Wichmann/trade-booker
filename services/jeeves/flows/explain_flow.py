import datetime
from dataclasses import dataclass
import random
from prefect import flow
from prefect.logging import get_run_logger
from flows.models.explain_flow import AgentExplainRequest, AgentExplainResponse
from pydantic_ai import Agent, RunContext
from pydantic_ai.durable_exec.prefect import PrefectAgent
from pydantic import BaseModel


class BookedTrade(BaseModel):
    symbol: str
    quantity: float
    timestamp: datetime.datetime

@dataclass
class Deps:
    client_id: str


MODEL = "anthropic:claude-3-5-haiku-latest"
agent = Agent(
    model=MODEL,
    instructions="You are an agent responsible for explaining the margin requirements for prime customers of a large financial institution",
    name="jeeves",
    deps_type=Deps
)


@agent.tool
def get_requirement(ctx: RunContext[Deps]) -> int:
    """I think this provides context to the agent about what this tool does... Not sure though..."""
    return random.randrange(100_000, 100_000_000)


@agent.tool
def get_recently_booked_trades(ctx: RunContext[Deps]) -> list[BookedTrade]:
    """Return the clients recently booked trades"""
    logger = get_run_logger()
    logger.info(f"Retrieving recently booked trades for client {ctx.deps.client_id}")
    return [
        BookedTrade(
            symbol=random.choice(["APPL", "TSLA", "GOOG"]),
            quantity=float(random.randint(1, 10_0000)),
            timestamp=datetime.datetime.now(),
        )
        for _ in range(10)
    ]

@agent.tool_plain
def calculate_margin(trades: list[BookedTrade]) -> int:
    """Calculate the margin requirement for the given trades"""
    logger = get_run_logger()
    logger.info(f"Calculating margin for trades {trades}")
    return random.randrange(100_000, 50_000_000)

@flow(persist_result=True)
async def explain_flow(req: AgentExplainRequest):
    logger = get_run_logger()
    run = await PrefectAgent(agent).run(req.message, output_type=str, deps=Deps(client_id=req.client_id))

    resp = AgentExplainResponse(
        conversation_id=req.conversation_id,
        message=run.output,
        model_used=MODEL,
        tokens_used=10000,
    )
    logger.info(f"Hello from Prefect! tokens_used = {resp.tokens_used}")
    return resp
