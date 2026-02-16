from prefect import flow
from prefect.logging import get_run_logger
from flows.models.explain_flow import AgentExplainRequest, AgentExplainResponse

MODEL = "foobar"

@flow(persist_result=True)
def explain_flow(req: AgentExplainRequest):
    logger = get_run_logger()
    resp = AgentExplainResponse(conversation_id=req.conversation_id, message="Hello from the LLM. LoL", model_used=MODEL, tokens_used=10000)
    logger.info(f"Hello from Prefect! tokens_used = {resp.tokens_used}")
    return resp
