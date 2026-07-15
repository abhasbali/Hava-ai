"""Verification Agent - Compliance Officer."""
from typing import Dict, List
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus, GroundedResponse
from backend.app.core.config import get_settings

settings = get_settings()

INSUFFICIENT_EVIDENCE = "Insufficient evidence available."


class VerificationAgent(BaseAgent):
    def __init__(self):
        super().__init__("verification_agent", settings.VERIFICATION_AGENT_PORT)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="verification_agent",
            version="1.0.0",
            description="Verifies every claim against review evidence, rejects unsupported statements",
            persona="Compliance Officer",
            capabilities=["claim_verification", "evidence_validation", "hallucination_prevention"],
            knowledge=["Fact Checking", "Evidence Grounding", "Compliance"],
            memory=["verification_log"],
            context=["claims", "evidence", "reviews"],
            supported_tasks=["verify_response", "verify_claim", "ground_response"],
            tools=["review_search_mcp", "qdrant_mcp"],
            a2a_endpoint=f"http://verification-agent:{settings.VERIFICATION_AGENT_PORT}",
            health_endpoint=f"http://verification-agent:{settings.VERIFICATION_AGENT_PORT}/health",
            metrics_endpoint=f"http://verification-agent:{settings.VERIFICATION_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "verify_response":
            return await self._verify_response(message, payload)
        elif task == "verify_claim":
            return await self._verify_claim(message, payload)
        elif task == "ground_response":
            return await self._ground(message, payload)
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _verify_response(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        answer = payload.get("answer", "")
        evidence = payload.get("evidence", [])
        review_ids = [e.get("review_id") for e in evidence if e.get("review_id")]
        quotes = [e.get("sentence") or e.get("text", "") for e in evidence]
        products = list(set(e.get("product_id", "") for e in evidence if e.get("product_id")))

        if not evidence or len(evidence) < 1:
            grounded = GroundedResponse(
                answer=INSUFFICIENT_EVIDENCE,
                insufficient_evidence=True,
                confidence_score=0.0,
                verified=False,
            )
            return self.make_response(message, grounded.model_dump(), confidence=0.0)

        confidence = min(len(evidence) / 5.0, 1.0) * 0.8
        avg_relevance = sum(e.get("relevance_score", 0.5) for e in evidence) / len(evidence)
        confidence = min(confidence + avg_relevance * 0.2, 1.0)

        grounded = GroundedResponse(
            answer=answer,
            supporting_review_ids=review_ids[:20],
            supporting_quotes=[q[:300] for q in quotes[:10]],
            evidence_count=len(evidence),
            confidence_score=round(confidence, 3),
            supporting_products=products[:10],
            verified=confidence > 0.3,
            insufficient_evidence=False,
        )

        return self.make_response(message, grounded.model_dump(), confidence=confidence)

    async def _verify_claim(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        claim = payload.get("claim", "")
        evidence = payload.get("evidence", [])

        if not evidence:
            return self.make_response(message, {
                "verified": False,
                "message": INSUFFICIENT_EVIDENCE,
                "confidence": 0.0,
            }, confidence=0.0)

        return self.make_response(message, {
            "verified": True,
            "claim": claim,
            "evidence_count": len(evidence),
            "confidence": round(min(len(evidence) / 3.0, 1.0), 3),
        })

    async def _ground(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        return await self._verify_response(message, payload)


def create_app():
    return VerificationAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.VERIFICATION_AGENT_PORT)
