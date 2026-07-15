"""Evidence Extraction Agent - Evidence Mining Specialist."""
import re
from typing import Dict, List
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()


class EvidenceAgent(BaseAgent):
    def __init__(self):
        super().__init__("evidence_agent", settings.EVIDENCE_AGENT_PORT)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="evidence_agent",
            version="1.0.0",
            description="Extracts supporting evidence from reviews to ground all claims",
            persona="Evidence Mining Specialist",
            capabilities=["evidence_extraction", "quote_mining", "confidence_scoring"],
            knowledge=["Information Extraction", "Quote Mining", "Evidence Scoring"],
            memory=["evidence_cache"],
            context=["query", "reviews", "aspects"],
            supported_tasks=["extract_evidence", "find_supporting_reviews", "score_evidence"],
            tools=["qdrant_mcp", "review_search_mcp"],
            a2a_endpoint=f"http://evidence-agent:{settings.EVIDENCE_AGENT_PORT}",
            health_endpoint=f"http://evidence-agent:{settings.EVIDENCE_AGENT_PORT}/health",
            metrics_endpoint=f"http://evidence-agent:{settings.EVIDENCE_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "extract_evidence":
            return await self._extract(message, payload)
        elif task == "find_supporting_reviews":
            return await self._find_supporting(message, payload)
        elif task == "score_evidence":
            return await self._score(message, payload)
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _extract(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        query = payload.get("query", "")
        aspect = payload.get("aspect", "")
        keywords = set(re.findall(r'\b\w{3,}\b', (query + " " + aspect).lower()))

        evidence_list = []
        for review in reviews:
            text = review.get("cleaned_text") or review.get("review_text", "")
            rid = review.get("review_id", "")
            sentences = re.split(r'[.!?]+', text)
            for sentence in sentences:
                sentence = sentence.strip()
                if len(sentence) < 15:
                    continue
                lower_s = sentence.lower()
                relevance = sum(1 for k in keywords if k in lower_s) / max(len(keywords), 1)
                if relevance > 0.1 or aspect.replace("_", " ") in lower_s:
                    evidence_list.append({
                        "review_id": rid,
                        "sentence": sentence,
                        "relevance_score": round(relevance, 3),
                        "product_id": review.get("product_id", ""),
                        "rating": review.get("rating", 0),
                        "date": review.get("review_date", ""),
                    })

        evidence_list.sort(key=lambda x: x["relevance_score"], reverse=True)
        top = evidence_list[:50]
        return self.make_response(message, {
            "evidence": top,
            "evidence_count": len(top),
            "total_searched": len(reviews),
        }, confidence=0.85 if top else 0.1,
        evidence=top[:10])

    async def _find_supporting(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        claim = payload.get("claim", "")
        reviews = payload.get("reviews", [])
        claim_words = set(re.findall(r'\b\w{3,}\b', claim.lower()))

        supporting = []
        for review in reviews:
            text = (review.get("cleaned_text") or review.get("review_text", "")).lower()
            overlap = sum(1 for w in claim_words if w in text) / max(len(claim_words), 1)
            if overlap > 0.2:
                supporting.append({
                    "review_id": review.get("review_id"),
                    "text": review.get("review_text", "")[:300],
                    "overlap_score": round(overlap, 3),
                    "rating": review.get("rating"),
                })
        supporting.sort(key=lambda x: x["overlap_score"], reverse=True)
        return self.make_response(message, {
            "supporting_reviews": supporting[:20],
            "count": len(supporting),
        })

    async def _score(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        evidence = payload.get("evidence", [])
        count = len(evidence)
        if count == 0:
            return self.make_response(message, {
                "score": 0.0,
                "sufficient": False,
                "message": "Insufficient evidence available.",
            }, confidence=0.0)

        avg_relevance = sum(e.get("relevance_score", 0) for e in evidence) / count
        score = min(1.0, avg_relevance * (1 + min(count / 10, 1)))
        return self.make_response(message, {
            "score": round(score, 3),
            "sufficient": score > 0.3,
            "evidence_count": count,
        }, confidence=round(score, 3))


def create_app():
    return EvidenceAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.EVIDENCE_AGENT_PORT)
