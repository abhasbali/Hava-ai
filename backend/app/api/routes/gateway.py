"""FastAPI Gateway - Main API routes."""
import uuid
from typing import Dict, Any, Optional, List
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from backend.app.schemas.a2a import A2AMessage, TaskStatus
from backend.a2a.protocol import A2AClient
from backend.app.core.config import get_settings
from backend.app.core.logging import setup_logging

settings = get_settings()
logger = setup_logging("gateway")
router = APIRouter()

# Internal A2A client for gateway -> orchestrator
_orchestrator_client = A2AClient(timeout=180.0)


class QueryRequest(BaseModel):
    query: str
    context: Dict[str, Any] = {}


class PipelineRequest(BaseModel):
    source: str = "demo"
    limit: int = 200
    category: str = "Home_and_Kitchen"
    file_path: Optional[str] = None


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    context: Dict[str, Any] = {}


@router.post("/query")
async def process_query(request: QueryRequest):
    """Process a natural language query through the agent pipeline."""
    workflow_id = str(uuid.uuid4())
    try:
        message = A2AMessage(
            workflow_id=workflow_id,
            task="process_query",
            sender="gateway",
            receiver="orchestrator",
            payload={"query": request.query, **request.context},
        )
        import httpx
        async with httpx.AsyncClient(timeout=180.0) as client:
            resp = await client.post(
                f"http://orchestrator:{settings.ORCHESTRATOR_PORT}/a2a/task",
                json=message.model_dump(mode="json"),
            )
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pipeline/run")
async def run_pipeline(request: PipelineRequest):
    """Run the full ingestion-to-analysis pipeline."""
    workflow_id = str(uuid.uuid4())
    try:
        message = A2AMessage(
            workflow_id=workflow_id,
            task="run_pipeline",
            sender="gateway",
            receiver="orchestrator",
            payload=request.model_dump(),
        )
        import httpx
        async with httpx.AsyncClient(timeout=300.0) as client:
            resp = await client.post(
                f"http://orchestrator:{settings.ORCHESTRATOR_PORT}/a2a/task",
                json=message.model_dump(mode="json"),
            )
            resp.raise_for_status()
            return resp.json()
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/chat")
async def chat(request: ChatRequest):
    """Chat endpoint for the PM Copilot."""
    last_message = request.messages[-1].content if request.messages else ""
    return await process_query(QueryRequest(query=last_message, context=request.context))


@router.get("/agents")
async def list_agents():
    """List all registered agents and their status."""
    import httpx
    agents = {}
    for name, base in {
        "orchestrator": f"http://orchestrator:{settings.ORCHESTRATOR_PORT}",
        "ingestion_agent": f"http://ingestion-agent:{settings.INGESTION_AGENT_PORT}",
        "cleaning_agent": f"http://cleaning-agent:{settings.CLEANING_AGENT_PORT}",
        "product_resolution_agent": f"http://product-resolution-agent:{settings.PRODUCT_RESOLUTION_AGENT_PORT}",
        "aspect_discovery_agent": f"http://aspect-discovery-agent:{settings.ASPECT_DISCOVERY_AGENT_PORT}",
        "sentiment_agent": f"http://sentiment-agent:{settings.SENTIMENT_AGENT_PORT}",
        "evidence_agent": f"http://evidence-agent:{settings.EVIDENCE_AGENT_PORT}",
        "trend_agent": f"http://trend-agent:{settings.TREND_AGENT_PORT}",
        "root_cause_agent": f"http://root-cause-agent:{settings.ROOT_CAUSE_AGENT_PORT}",
        "recommendation_agent": f"http://recommendation-agent:{settings.RECOMMENDATION_AGENT_PORT}",
        "verification_agent": f"http://verification-agent:{settings.VERIFICATION_AGENT_PORT}",
        "report_agent": f"http://report-agent:{settings.REPORT_AGENT_PORT}",
        "conversation_agent": f"http://conversation-agent:{settings.CONVERSATION_AGENT_PORT}",
    }.items():
        try:
            async with httpx.AsyncClient(timeout=3.0) as client:
                health = await client.get(f"{base}/health")
                card = await client.get(f"{base}/agent-card")
                metrics = await client.get(f"{base}/metrics")
                agents[name] = {
                    "health": health.json(),
                    "card": card.json(),
                    "metrics": metrics.json(),
                }
        except Exception:
            agents[name] = {"health": {"status": "unreachable"}, "card": {}, "metrics": {}}
    return {"agents": agents}


@router.get("/agents/{agent_name}/card")
async def get_agent_card(agent_name: str):
    import httpx
    base_urls = {
        "orchestrator": f"http://orchestrator:{settings.ORCHESTRATOR_PORT}",
        "ingestion_agent": f"http://ingestion-agent:{settings.INGESTION_AGENT_PORT}",
        "cleaning_agent": f"http://cleaning-agent:{settings.CLEANING_AGENT_PORT}",
        "product_resolution_agent": f"http://product-resolution-agent:{settings.PRODUCT_RESOLUTION_AGENT_PORT}",
        "aspect_discovery_agent": f"http://aspect-discovery-agent:{settings.ASPECT_DISCOVERY_AGENT_PORT}",
        "sentiment_agent": f"http://sentiment-agent:{settings.SENTIMENT_AGENT_PORT}",
        "evidence_agent": f"http://evidence-agent:{settings.EVIDENCE_AGENT_PORT}",
        "trend_agent": f"http://trend-agent:{settings.TREND_AGENT_PORT}",
        "root_cause_agent": f"http://root-cause-agent:{settings.ROOT_CAUSE_AGENT_PORT}",
        "recommendation_agent": f"http://recommendation-agent:{settings.RECOMMENDATION_AGENT_PORT}",
        "verification_agent": f"http://verification-agent:{settings.VERIFICATION_AGENT_PORT}",
        "report_agent": f"http://report-agent:{settings.REPORT_AGENT_PORT}",
        "conversation_agent": f"http://conversation-agent:{settings.CONVERSATION_AGENT_PORT}",
    }
    base = base_urls.get(agent_name)
    if not base:
        raise HTTPException(status_code=404, detail="Agent not found")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{base}/agent-card")
            return resp.json()
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e))


@router.get("/workflow/{workflow_id}")
async def get_workflow(workflow_id: str):
    import httpx
    message = A2AMessage(
        workflow_id=workflow_id,
        task="get_workflow_state",
        sender="gateway",
        receiver="orchestrator",
        payload={"workflow_id": workflow_id},
    )
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"http://orchestrator:{settings.ORCHESTRATOR_PORT}/a2a/task",
                json=message.model_dump(mode="json"),
            )
            return resp.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health():
    return {"status": "healthy", "service": "hava-gateway"}
