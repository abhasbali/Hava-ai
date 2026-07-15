"""Orchestrator Agent - Central Planner and Coordinator."""
import uuid
import time
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.a2a.protocol import a2a_client, A2AClient
from backend.app.core.config import get_settings
from backend.app.core.logging import setup_logging

settings = get_settings()
logger = setup_logging("orchestrator")

AGENT_REGISTRY = {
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


class Orchestrator(BaseAgent):
    def __init__(self):
        super().__init__("orchestrator", settings.ORCHESTRATOR_PORT)
        self.a2a = A2AClient(timeout=120.0)
        self._workflow_states: Dict[str, Dict] = {}
        self._review_cache: List[Dict] = []
        self._processed_reviews: List[Dict] = []
        self._register_agents()

    def _register_agents(self):
        for name, base_url in AGENT_REGISTRY.items():
            port = base_url.split(":")[-1]
            card = AgentCard(
                name=name,
                description=f"HAVA {name}",
                persona="Agent",
                capabilities=[],
                knowledge=[],
                memory=[],
                context=[],
                supported_tasks=[],
                tools=[],
                a2a_endpoint=base_url,
                health_endpoint=f"{base_url}/health",
                metrics_endpoint=f"{base_url}/metrics",
            )
            self.a2a.register_agent(card)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="orchestrator",
            version="1.0.0",
            description="Central planner that discovers agents, routes tasks, and merges outputs",
            persona="AI Systems Architect",
            capabilities=[
                "agent_discovery", "task_routing", "workflow_management",
                "state_tracking", "failure_recovery", "output_merging",
            ],
            knowledge=["Multi-Agent Systems", "Workflow Orchestration", "A2A Protocol"],
            memory=["workflow_states", "execution_history", "agent_registry"],
            context=["user_request", "available_agents", "workflow_state"],
            supported_tasks=["process_query", "run_pipeline", "get_workflow_state"],
            tools=[],
            a2a_endpoint=f"http://orchestrator:{settings.ORCHESTRATOR_PORT}",
            health_endpoint=f"http://orchestrator:{settings.ORCHESTRATOR_PORT}/health",
            metrics_endpoint=f"http://orchestrator:{settings.ORCHESTRATOR_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        if task == "process_query":
            return await self._process_query(message)
        elif task == "run_pipeline":
            return await self._run_pipeline(message)
        elif task == "get_workflow_state":
            wid = message.payload.get("workflow_id", "")
            state = self._workflow_states.get(wid, {})
            return self.make_response(message, {"state": state})
        elif task == "get_agents":
            agents = self.a2a.discover_agents()
            return self.make_response(message, {
                "agents": {k: v.model_dump() for k, v in agents.items()}
            })
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _process_query(self, message: A2AMessage) -> A2AResponse:
        query = message.payload.get("query", "")
        workflow_id = message.workflow_id

        self._workflow_states[workflow_id] = {
            "status": "started",
            "query": query,
            "steps": [],
            "started_at": datetime.utcnow().isoformat(),
        }

        # Step 1: Parse the query
        parse_msg = A2AMessage(
            workflow_id=workflow_id,
            task="parse_query",
            sender="orchestrator",
            receiver="conversation_agent",
            payload={"query": query},
        )
        parse_result = await self.a2a.send_task(parse_msg)
        self._add_step(workflow_id, "parse_query", parse_result)

        if parse_result.status == TaskStatus.FAILED:
            return self._make_error_response(message, "Query parsing failed")

        intent = parse_result.payload.get("intent", "general")
        required_agents = parse_result.payload.get("required_agents", [])

        # Step 2: Ensure we have processed reviews
        if not self._processed_reviews:
            await self._ensure_reviews(workflow_id)

        # Step 3: Execute required agents based on intent
        results = {}

        # Evidence extraction always runs
        evidence_msg = A2AMessage(
            workflow_id=workflow_id,
            task="extract_evidence",
            sender="orchestrator",
            receiver="evidence_agent",
            payload={"reviews": self._processed_reviews[:200], "query": query, "aspect": intent},
        )
        evidence_result = await self.a2a.send_task(evidence_msg)
        self._add_step(workflow_id, "extract_evidence", evidence_result)
        results["evidence"] = evidence_result.payload

        if "trend_agent" in required_agents:
            trend_msg = A2AMessage(
                workflow_id=workflow_id,
                task="detect_trends",
                sender="orchestrator",
                receiver="trend_agent",
                payload={"reviews": self._processed_reviews},
            )
            trend_result = await self.a2a.send_task(trend_msg)
            self._add_step(workflow_id, "detect_trends", trend_result)
            results["trends"] = trend_result.payload

        if "root_cause_agent" in required_agents:
            rc_msg = A2AMessage(
                workflow_id=workflow_id,
                task="analyze_root_causes",
                sender="orchestrator",
                receiver="root_cause_agent",
                payload={"reviews": self._processed_reviews},
            )
            rc_result = await self.a2a.send_task(rc_msg)
            self._add_step(workflow_id, "root_cause_analysis", rc_result)
            results["root_causes"] = rc_result.payload

        if "recommendation_agent" in required_agents:
            rec_msg = A2AMessage(
                workflow_id=workflow_id,
                task="generate_recommendations",
                sender="orchestrator",
                receiver="recommendation_agent",
                payload={
                    "root_causes": results.get("root_causes", {}).get("root_causes", []),
                    "trends": results.get("trends", {}).get("trends", []),
                },
            )
            rec_result = await self.a2a.send_task(rec_msg)
            self._add_step(workflow_id, "recommendations", rec_result)
            results["recommendations"] = rec_result.payload

        if "report_agent" in required_agents:
            report_msg = A2AMessage(
                workflow_id=workflow_id,
                task="generate_summary",
                sender="orchestrator",
                receiver="report_agent",
                payload={
                    "trends": results.get("trends", {}).get("trends", []),
                    "root_causes": results.get("root_causes", {}).get("root_causes", []),
                    "recommendations": results.get("recommendations", {}).get("recommendations", []),
                    "total_reviews": len(self._processed_reviews),
                },
            )
            report_result = await self.a2a.send_task(report_msg)
            self._add_step(workflow_id, "report", report_result)
            results["report"] = report_result.payload

        # Step 4: Build answer from results
        answer = self._build_answer(query, intent, results)

        # Step 5: Verify with evidence
        verify_msg = A2AMessage(
            workflow_id=workflow_id,
            task="verify_response",
            sender="orchestrator",
            receiver="verification_agent",
            payload={
                "answer": answer,
                "evidence": results.get("evidence", {}).get("evidence", []),
            },
        )
        verify_result = await self.a2a.send_task(verify_msg)
        self._add_step(workflow_id, "verification", verify_result)

        # Step 6: Format response
        format_msg = A2AMessage(
            workflow_id=workflow_id,
            task="format_response",
            sender="orchestrator",
            receiver="conversation_agent",
            payload={
                "grounded_response": verify_result.payload,
                "original_query": query,
            },
        )
        format_result = await self.a2a.send_task(format_msg)
        self._add_step(workflow_id, "format", format_result)

        self._workflow_states[workflow_id]["status"] = "completed"
        self._workflow_states[workflow_id]["completed_at"] = datetime.utcnow().isoformat()

        return self.make_response(message, {
            "response": format_result.payload.get("formatted_response", ""),
            "grounded": verify_result.payload,
            "workflow_id": workflow_id,
            "intent": intent,
            "agents_used": required_agents,
            "results": {k: v for k, v in results.items() if k != "evidence"},
        })

    async def _run_pipeline(self, message: A2AMessage) -> A2AResponse:
        """Run the full ingestion-to-analysis pipeline."""
        workflow_id = message.workflow_id
        payload = message.payload
        limit = payload.get("limit", 200)

        self._workflow_states[workflow_id] = {
            "status": "pipeline_running",
            "started_at": datetime.utcnow().isoformat(),
            "steps": [],
        }

        # 1. Ingest
        ingest_msg = A2AMessage(
            workflow_id=workflow_id, task="ingest_reviews",
            sender="orchestrator", receiver="ingestion_agent",
            payload={"limit": limit, "category": "Home_and_Kitchen", **payload},
        )
        ingest_result = await self.a2a.send_task(ingest_msg)
        self._add_step(workflow_id, "ingestion", ingest_result)
        reviews = ingest_result.payload.get("reviews", [])

        if not reviews:
            return self.make_response(message, {"error": "No reviews ingested"}, TaskStatus.FAILED)

        # 2. Clean
        clean_msg = A2AMessage(
            workflow_id=workflow_id, task="clean_reviews",
            sender="orchestrator", receiver="cleaning_agent",
            payload={"reviews": reviews},
        )
        clean_result = await self.a2a.send_task(clean_msg)
        self._add_step(workflow_id, "cleaning", clean_result)
        reviews = clean_result.payload.get("reviews", [])

        # 3. Product resolution
        resolve_msg = A2AMessage(
            workflow_id=workflow_id, task="map_category",
            sender="orchestrator", receiver="product_resolution_agent",
            payload={"reviews": reviews},
        )
        resolve_result = await self.a2a.send_task(resolve_msg)
        self._add_step(workflow_id, "product_resolution", resolve_result)
        reviews = resolve_result.payload.get("reviews", reviews)

        # 4. Aspect discovery
        aspect_msg = A2AMessage(
            workflow_id=workflow_id, task="extract_aspects",
            sender="orchestrator", receiver="aspect_discovery_agent",
            payload={"reviews": reviews},
        )
        aspect_result = await self.a2a.send_task(aspect_msg)
        self._add_step(workflow_id, "aspect_discovery", aspect_result)
        reviews = aspect_result.payload.get("reviews", reviews)

        # 5. Sentiment analysis
        sentiment_msg = A2AMessage(
            workflow_id=workflow_id, task="analyze_sentiment",
            sender="orchestrator", receiver="sentiment_agent",
            payload={"reviews": reviews},
        )
        sentiment_result = await self.a2a.send_task(sentiment_msg)
        self._add_step(workflow_id, "sentiment_analysis", sentiment_result)
        reviews = sentiment_result.payload.get("reviews", reviews)

        # Cache processed reviews
        self._processed_reviews = reviews
        self._review_cache = reviews

        self._workflow_states[workflow_id]["status"] = "pipeline_completed"
        self._workflow_states[workflow_id]["completed_at"] = datetime.utcnow().isoformat()

        return self.make_response(message, {
            "status": "pipeline_completed",
            "reviews_processed": len(reviews),
            "workflow_id": workflow_id,
            "steps": self._workflow_states[workflow_id]["steps"],
        })

    async def _ensure_reviews(self, workflow_id: str):
        """Ensure processed reviews are available."""
        if self._processed_reviews:
            return
        pipeline_msg = A2AMessage(
            workflow_id=workflow_id,
            task="run_pipeline",
            sender="orchestrator",
            receiver="orchestrator",
            payload={"limit": 200},
        )
        await self._run_pipeline(pipeline_msg)

    def _build_answer(self, query: str, intent: str, results: Dict) -> str:
        parts = []
        evidence = results.get("evidence", {}).get("evidence", [])

        if intent == "trend_analysis":
            trends = results.get("trends", {}).get("trends", [])
            if trends:
                growing = [t for t in trends if t.get("direction") == "growing"]
                declining = [t for t in trends if t.get("direction") == "declining"]
                if growing:
                    parts.append(f"Growing concerns: {', '.join(t['aspect'].replace('_', ' ') for t in growing[:5])}")
                if declining:
                    parts.append(f"Declining issues: {', '.join(t['aspect'].replace('_', ' ') for t in declining[:5])}")
            else:
                parts.append("No significant trends detected in the current data.")

        elif intent == "root_cause_analysis":
            rcs = results.get("root_causes", {}).get("root_causes", [])
            if rcs:
                for rc in rcs[:3]:
                    causes_str = "; ".join(rc.get("probable_causes", [])[:2])
                    parts.append(
                        f"{rc['cluster'].replace('_', ' ').title()} ({rc.get('complaint_count', 0)} complaints): {causes_str}"
                    )
            else:
                parts.append("Insufficient evidence available.")

        elif intent == "recommendations":
            recs = results.get("recommendations", {}).get("recommendations", [])
            if recs:
                for r in recs[:5]:
                    parts.append(f"[{r['priority'].upper()}] {r['title']}")
            else:
                parts.append("Insufficient evidence available.")

        elif intent == "summary":
            summary = results.get("report", {}).get("summary", {})
            if summary:
                overview = summary.get("overview", {})
                parts.append(f"Analyzed {overview.get('total_reviews_analyzed', 0)} reviews")
                parts.append(f"Tracking {overview.get('aspects_tracked', 0)} aspects")
                parts.append(f"Found {overview.get('growing_concerns', 0)} growing concerns")
                parts.append(f"Identified {overview.get('root_causes_identified', 0)} root causes")
                findings = summary.get("key_findings", [])
                for f in findings[:3]:
                    parts.append(f)

        else:
            if evidence:
                parts.append(f"Found {len(evidence)} relevant reviews for your query.")
                for e in evidence[:3]:
                    parts.append(f"• {e.get('sentence', '')[:200]}")
            else:
                parts.append("Insufficient evidence available.")

        return "\n".join(parts) if parts else "Insufficient evidence available."

    def _add_step(self, workflow_id: str, step_name: str, result: A2AResponse):
        if workflow_id in self._workflow_states:
            self._workflow_states[workflow_id]["steps"].append({
                "step": step_name,
                "status": result.status.value,
                "time_ms": result.execution_time_ms,
                "timestamp": datetime.utcnow().isoformat(),
            })

    def _make_error_response(self, message: A2AMessage, error: str) -> A2AResponse:
        return self.make_response(message, {"error": error}, TaskStatus.FAILED)


def create_app():
    return Orchestrator().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.ORCHESTRATOR_PORT)
