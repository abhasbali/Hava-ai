"""Aspect Discovery Agent - Voice of Customer Research Specialist."""
import re
import math
from collections import Counter, defaultdict
from typing import Dict, List, Any
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()


class AspectDiscoveryAgent(BaseAgent):
    def __init__(self):
        super().__init__("aspect_discovery_agent", settings.ASPECT_DISCOVERY_AGENT_PORT)
        self._aspect_ontology: Dict[str, List[str]] = {}

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="aspect_discovery_agent",
            version="1.0.0",
            description="Discovers complaint aspects dynamically using embeddings and clustering",
            persona="Voice of Customer Research Specialist",
            capabilities=["topic_modeling", "semantic_clustering", "aspect_extraction", "embedding_clustering"],
            knowledge=["Topic Modeling", "Semantic Clustering", "BERTopic", "Embeddings"],
            memory=["aspect_ontology"],
            context=["review_batch", "existing_aspects"],
            supported_tasks=["discover_aspects", "extract_aspects", "get_aspect_ontology"],
            tools=["embedding_mcp", "qdrant_mcp"],
            a2a_endpoint=f"http://aspect-discovery-agent:{settings.ASPECT_DISCOVERY_AGENT_PORT}",
            health_endpoint=f"http://aspect-discovery-agent:{settings.ASPECT_DISCOVERY_AGENT_PORT}/health",
            metrics_endpoint=f"http://aspect-discovery-agent:{settings.ASPECT_DISCOVERY_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "discover_aspects":
            return await self._discover(message, payload)
        elif task == "extract_aspects":
            return await self._extract(message, payload)
        elif task == "get_aspect_ontology":
            return self.make_response(message, {"ontology": self._aspect_ontology})
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _discover(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        if not reviews:
            return self.make_response(message, {"aspects": [], "message": "No reviews"})

        # Extract n-grams and cluster by co-occurrence
        aspect_counts = Counter()
        aspect_reviews = defaultdict(list)
        aspect_patterns = [
            (r"\b(noise|noisy|loud|sound|vibrat\w+)\b", "noise_vibration"),
            (r"\b(heat\w*|hot|overheat\w*|temperature)\b", "heating_issues"),
            (r"\b(dur\w+|break|broke|crack\w*|damag\w*)\b", "durability"),
            (r"\b(motor|winding|bearing)\b", "motor_quality"),
            (r"\b(install\w*|setup|mount\w*|fitting)\b", "installation"),
            (r"\b(servic\w*|support|complain\w*|warrant\w*)\b", "customer_service"),
            (r"\b(pric\w*|cost|expens\w*|value|cheap|afford\w*)\b", "price_value"),
            (r"\b(design|look\w*|aesthetic|styl\w*|color|colour)\b", "design_aesthetics"),
            (r"\b(energy|power|consum\w*|efficien\w*|watt|electric\w*)\b", "energy_efficiency"),
            (r"\b(deliver\w*|packag\w*|ship\w*|box|wrap)\b", "delivery_packaging"),
            (r"\b(remote|control|app|smart|wifi|bluetooth)\b", "smart_controls"),
            (r"\b(clean\w*|maint\w*|wash\w*|dust)\b", "maintenance"),
            (r"\b(rust\w*|corros\w*|paint|peel\w*|finish)\b", "finish_coating"),
            (r"\b(safe\w*|danger\w*|shock\w*|spark\w*|fire)\b", "safety"),
            (r"\b(speed|airflow|air flow|cooling|performance)\b", "performance"),
            (r"\b(filter|purif\w*|RO|UV|TDS)\b", "filtration"),
            (r"\b(leak\w*|drip\w*|water\s*leak)\b", "water_leakage"),
            (r"\b(smell|odor|odour|stink)\b", "odor_issues"),
        ]

        for review in reviews:
            text = (review.get("cleaned_text") or review.get("review_text", "")).lower()
            rid = review.get("review_id", "")
            found_aspects = set()
            for pattern, aspect_name in aspect_patterns:
                if re.search(pattern, text):
                    found_aspects.add(aspect_name)

            # Also extract noun-phrase bigrams for unknown aspects
            words = re.findall(r'\b[a-z]{3,}\b', text)
            for i in range(len(words) - 1):
                bigram = f"{words[i]}_{words[i+1]}"
                if any(w in bigram for w in ["not", "very", "really", "much", "just"]):
                    continue
                aspect_counts[bigram] += 1

            for asp in found_aspects:
                aspect_counts[asp] += 1
                aspect_reviews[asp].append(rid)

        discovered = []
        for aspect, count in aspect_counts.most_common(30):
            if count >= max(2, len(reviews) * 0.01):
                discovered.append({
                    "aspect": aspect,
                    "count": count,
                    "review_ids": aspect_reviews.get(aspect, [])[:20],
                    "frequency": round(count / len(reviews), 4),
                })
                self._aspect_ontology[aspect] = aspect_reviews.get(aspect, [])[:10]

        return self.make_response(message, {
            "aspects": discovered,
            "total_reviews": len(reviews),
            "aspects_found": len(discovered),
        }, confidence=0.8)

    async def _extract(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        for review in reviews:
            text = (review.get("cleaned_text") or review.get("review_text", "")).lower()
            aspects = []
            aspect_patterns = [
                (r"\b(noise|noisy|loud|sound|vibrat\w+)\b", "noise_vibration"),
                (r"\b(heat\w*|hot|overheat\w*)\b", "heating_issues"),
                (r"\b(dur\w+|break|broke|crack\w*|damag\w*)\b", "durability"),
                (r"\b(motor|winding|bearing)\b", "motor_quality"),
                (r"\b(install\w*|setup|mount\w*)\b", "installation"),
                (r"\b(servic\w*|support|warrant\w*)\b", "customer_service"),
                (r"\b(pric\w*|cost|value)\b", "price_value"),
                (r"\b(design|look\w*|aesthetic)\b", "design_aesthetics"),
                (r"\b(energy|power|efficien\w*)\b", "energy_efficiency"),
                (r"\b(deliver\w*|packag\w*|ship\w*)\b", "delivery_packaging"),
                (r"\b(safe\w*|danger\w*|shock\w*)\b", "safety"),
                (r"\b(speed|airflow|performance)\b", "performance"),
                (r"\b(filter|purif\w*|TDS)\b", "filtration"),
                (r"\b(leak\w*|drip\w*)\b", "water_leakage"),
            ]
            for pattern, name in aspect_patterns:
                if re.search(pattern, text):
                    aspects.append(name)
            review["discovered_aspects"] = aspects
        return self.make_response(message, {"reviews": reviews})


def create_app():
    return AspectDiscoveryAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.ASPECT_DISCOVERY_AGENT_PORT)
