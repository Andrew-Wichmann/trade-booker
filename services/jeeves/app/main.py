from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.models import Base
from app.database import engine
from app.schemas import ExplainRequest, ExplainResponse
from flows.models.explain_flow import AgentExplainRequest, AgentExplainResponse
from prefect.deployments import arun_deployment


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    description="Jeeves is a chat app that helps clients understand their margin requirements",
    lifespan=lifespan,
)


@app.get("/healthcheck")
def healthcheck():
    return {"hello": "world"}


@app.post("/explain")
async def explain(request: ExplainRequest):
    if request.conversation_id:
        conversation_id = request.conversation_id
    else:
        print("NEED TO FIGURE OUT HOW TO START A CONVERSATION. ISN'T THAT THE TRUTH?!")
        conversation_id = 1234
    flow_run = await arun_deployment(
        name="explain-flow/explain-flow",
        parameters={
            "req": AgentExplainRequest(
                client_id=request.client_id,
                conversation_id=conversation_id,
                message=request.message,
            )
        },
    )
    if flow_run is None or flow_run.state is None:
        return {"oh": "shit"}
    result: AgentExplainResponse = await flow_run.state.aresult()
    print(f"TOKENS USED!? {result.tokens_used}")

    return ExplainResponse(message=result.message, conversation_id=conversation_id)
