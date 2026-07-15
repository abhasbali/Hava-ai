"""Recommendation Agent - Senior Product Manager."""
from typing import Dict
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()


class RecommendationAgent(BaseAgent):
    def __init__(self):
        super().__init__("recommendation_agent", settings.RECOMMENDATION_AGENT_PORT)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="recommendation_agent",
            version="1.0.0",
            description="Generates engineering recommendations backed by review evidence",
            persona="Senior Product Manager",
            capabilities=["recommendation_generation", "priority_ranking", "impact_estimation"],
            knowledge=["Product Management", "Quality Engineering", "Customer Voice"],
            memory=["recommendation_history"],
            context=["root_causes", "trends", "evidence"],
            supported_tasks=["generate_recommendations", "prioritize", "get_active_recommendations"],
            tools=["neo4j_mcp"],
            a2a_endpoint=f"http://recommendation-agent:{settings.RECOMMENDATION_AGENT_PORT}",
            health_endpoint=f"http://recommendation-agent:{settings.RECOMMENDATION_AGENT_PORT}/health",
            metrics_endpoint=f"http://recommendation-agent:{settings.RECOMMENDATION_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "generate_recommendations":
            return await self._generate(message, payload)
        elif task == "prioritize":
            return await self._prioritize(message, payload)
        elif task == "get_active_recommendations":
            recs = self.get_memory("recommendations", "long_term") or []
            return self.make_response(message, {"recommendations": recs})
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _generate(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        root_causes = payload.get("root_causes", [])
        trends = payload.get("trends", [])

        if not root_causes:
            return self.make_response(message, {
                "recommendations": [],
                "message": "Insufficient evidence available.",
            }, confidence=0.0)

        growing_aspects = {t["aspect"] for t in trends if t.get("direction") == "growing"}
        recommendations = []

        for rc in root_causes:
            cluster = rc.get("cluster", "")
            count = rc.get("complaint_count", 0)
            causes = rc.get("probable_causes", [])
            evidence = rc.get("evidence", [])

            if count < 2 and cluster not in growing_aspects:
                continue

            # Determine priority
            if cluster in growing_aspects and count >= 10:
                priority = "critical"
            elif count >= 10 or cluster in growing_aspects:
                priority = "high"
            elif count >= 5:
                priority = "medium"
            else:
                priority = "low"

            for cause in causes[:2]:
                recommendations.append({
                    "title": f"Address {cluster.replace('_', ' ').title()}: {cause}",
                    "description": f"Based on {count} customer complaints about {cluster.replace('_', ' ')}, "
                                   f"the probable root cause is: {cause}. "
                                   f"Recommend immediate investigation and corrective action.",
                    "priority": priority,
                    "cluster": cluster,
                    "evidence": evidence[:3],
                    "evidence_count": count,
                    "is_growing": cluster in growing_aspects,
                })

        recommendations.sort(
            key=lambda x: {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(x["priority"], 4)
        )
        self.update_memory("recommendations", recommendations, "long_term")
        return self.make_response(message, {
            "recommendations": recommendations,
            "total": len(recommendations),
        }, confidence=0.8)

    async def _prioritize(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        recommendations = payload.get("recommendations", [])
        recommendations.sort(
            key=lambda x: (
                {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(x.get("priority", "low"), 4),
                -x.get("evidence_count", 0),
            )
        )
        return self.make_response(message, {"recommendations": recommendations})


def create_app():
    return RecommendationAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.RECOMMENDATION_AGENT_PORT)
