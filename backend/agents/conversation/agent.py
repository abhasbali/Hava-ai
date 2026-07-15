"""Conversation Agent - AI Product Analyst."""
from typing import Dict
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()


class ConversationAgent(BaseAgent):
    def __init__(self):
        super().__init__("conversation_agent", settings.CONVERSATION_AGENT_PORT)
        self._conversation_history: list = []

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="conversation_agent",
            version="1.0.0",
            description="Interacts with Product Managers, always routing queries through the Orchestrator",
            persona="AI Product Analyst",
            capabilities=["natural_language_qa", "query_understanding", "conversation_management"],
            knowledge=["Product Management", "Customer Analytics", "NLU"],
            memory=["conversation_history"],
            context=["user_query", "conversation_state"],
            supported_tasks=["parse_query", "format_response", "manage_conversation"],
            tools=[],
            a2a_endpoint=f"http://conversation-agent:{settings.CONVERSATION_AGENT_PORT}",
            health_endpoint=f"http://conversation-agent:{settings.CONVERSATION_AGENT_PORT}/health",
            metrics_endpoint=f"http://conversation-agent:{settings.CONVERSATION_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload

        if task == "parse_query":
            return await self._parse(message, payload)
        elif task == "format_response":
            return await self._format(message, payload)
        elif task == "manage_conversation":
            return await self._manage(message, payload)
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _parse(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        query = payload.get("query", "")
        lower = query.lower()

        intent = "general"
        entities = {}
        required_agents = ["evidence_agent", "verification_agent"]

        if any(w in lower for w in ["trend", "growing", "increasing", "declining", "spike"]):
            intent = "trend_analysis"
            required_agents.extend(["trend_agent", "report_agent"])
        elif any(w in lower for w in ["root cause", "why", "reason", "cause"]):
            intent = "root_cause_analysis"
            required_agents.extend(["root_cause_agent", "recommendation_agent"])
        elif any(w in lower for w in ["compare", "versus", "vs", "difference"]):
            intent = "product_comparison"
            required_agents.extend(["report_agent"])
        elif any(w in lower for w in ["recommend", "suggest", "action", "improve"]):
            intent = "recommendations"
            required_agents.extend(["recommendation_agent", "root_cause_agent"])
        elif any(w in lower for w in ["sentiment", "feel", "opinion", "satisfaction"]):
            intent = "sentiment_query"
            required_agents.extend(["sentiment_agent", "report_agent"])
        elif any(w in lower for w in ["complaint", "issue", "problem", "negative"]):
            intent = "complaint_analysis"
            required_agents.extend(["aspect_discovery_agent", "root_cause_agent"])
        elif any(w in lower for w in ["summary", "overview", "report", "dashboard"]):
            intent = "summary"
            required_agents.extend(["report_agent"])

        # Extract product mentions
        import re
        product_keywords = ["fan", "heater", "purifier", "grinder", "light", "iron", "cooler", "wire"]
        for pk in product_keywords:
            if pk in lower:
                entities["product_type"] = pk

        self._conversation_history.append({"role": "user", "content": query})
        return self.make_response(message, {
            "intent": intent,
            "entities": entities,
            "required_agents": list(set(required_agents)),
            "query": query,
        })

    async def _format(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        grounded = payload.get("grounded_response", {})
        query = payload.get("original_query", "")

        if grounded.get("insufficient_evidence"):
            formatted = "Insufficient evidence available."
        else:
            answer = grounded.get("answer", "")
            evidence_count = grounded.get("evidence_count", 0)
            confidence = grounded.get("confidence_score", 0)
            quotes = grounded.get("supporting_quotes", [])

            formatted = f"{answer}\n\n"
            if evidence_count > 0:
                formatted += f"📊 Based on {evidence_count} supporting reviews "
                formatted += f"(confidence: {confidence:.0%})\n\n"
            if quotes:
                formatted += "📝 Supporting evidence:\n"
                for q in quotes[:3]:
                    formatted += f"  • \"{q[:200]}\"\n"

        self._conversation_history.append({"role": "assistant", "content": formatted})
        return self.make_response(message, {"formatted_response": formatted, "grounded": grounded})

    async def _manage(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        action = payload.get("action", "get_history")
        if action == "get_history":
            return self.make_response(message, {"history": self._conversation_history[-20:]})
        elif action == "clear":
            self._conversation_history.clear()
            return self.make_response(message, {"cleared": True})
        return self.make_response(message, {"history": self._conversation_history[-20:]})


def create_app():
    return ConversationAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.CONVERSATION_AGENT_PORT)
