"""Sentiment Analysis Agent - Customer Experience Analyst."""
import re
from typing import Dict, List
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()

POSITIVE_WORDS = set("great excellent amazing good nice love perfect best wonderful fantastic awesome happy satisfied quality recommend worth impressive efficient beautiful sturdy durable reliable".split())
NEGATIVE_WORDS = set("bad terrible awful poor worst horrible disappointed disappointing broken defective noise noisy leak faulty cheap flimsy waste useless dangerous unsafe damaged cracked rusted peeling".split())
NEGATION_WORDS = set("not no never don't doesn't didn't won't wouldn't isn't wasn't aren't weren't hardly barely neither nor".split())


class SentimentAgent(BaseAgent):
    def __init__(self):
        super().__init__("sentiment_agent", settings.SENTIMENT_AGENT_PORT)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="sentiment_agent",
            version="1.0.0",
            description="Performs aspect-level sentiment analysis on reviews",
            persona="Customer Experience Analyst",
            capabilities=["aspect_sentiment", "overall_sentiment", "confidence_scoring"],
            knowledge=["Sentiment Analysis", "Aspect-Based SA", "Lexicon Methods"],
            memory=["sentiment_lexicon", "calibration_data"],
            context=["review_batch", "aspects"],
            supported_tasks=["analyze_sentiment", "aspect_sentiment", "aggregate_sentiment"],
            tools=["embedding_mcp"],
            a2a_endpoint=f"http://sentiment-agent:{settings.SENTIMENT_AGENT_PORT}",
            health_endpoint=f"http://sentiment-agent:{settings.SENTIMENT_AGENT_PORT}/health",
            metrics_endpoint=f"http://sentiment-agent:{settings.SENTIMENT_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "analyze_sentiment":
            return await self._analyze(message, payload)
        elif task == "aspect_sentiment":
            return await self._aspect_sentiment(message, payload)
        elif task == "aggregate_sentiment":
            return await self._aggregate(message, payload)
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _analyze(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        for review in reviews:
            text = (review.get("cleaned_text") or review.get("review_text", "")).lower()
            rating = review.get("rating", 3.0)
            sentiment = self._compute_sentiment(text, rating)
            review["sentiment"] = sentiment

            # Aspect-level sentiment
            aspects = review.get("discovered_aspects", review.get("aspects", []))
            aspect_sentiments = []
            for aspect in aspects:
                asp_sent = self._aspect_level_sentiment(text, aspect)
                aspect_sentiments.append(asp_sent)
            review["aspect_sentiments"] = aspect_sentiments

        return self.make_response(message, {"reviews": reviews, "analyzed_count": len(reviews)})

    async def _aspect_sentiment(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        text = payload.get("text", "").lower()
        aspect = payload.get("aspect", "")
        result = self._aspect_level_sentiment(text, aspect)
        return self.make_response(message, result)

    async def _aggregate(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        from collections import defaultdict
        aspect_agg = defaultdict(lambda: {"pos": 0, "neg": 0, "neu": 0, "total": 0, "scores": []})
        for review in reviews:
            for asp_sent in review.get("aspect_sentiments", []):
                a = asp_sent["aspect"]
                s = asp_sent["sentiment"]
                aspect_agg[a][s] += 1
                aspect_agg[a]["total"] += 1
                aspect_agg[a]["scores"].append(asp_sent["score"])

        aggregated = {}
        for aspect, data in aspect_agg.items():
            scores = data["scores"]
            aggregated[aspect] = {
                "positive": data["pos"],
                "negative": data["neg"],
                "neutral": data["neu"],
                "total": data["total"],
                "avg_score": sum(scores) / max(len(scores), 1),
                "dominant_sentiment": max(["pos", "neg", "neu"], key=lambda x: data.get(x, 0)),
            }
        return self.make_response(message, {"aggregated": aggregated})

    def _compute_sentiment(self, text: str, rating: float) -> Dict:
        words = re.findall(r'\b\w+\b', text)
        pos_count = 0
        neg_count = 0
        negated = False
        for word in words:
            if word in NEGATION_WORDS:
                negated = True
                continue
            if word in POSITIVE_WORDS:
                if negated:
                    neg_count += 1
                else:
                    pos_count += 1
                negated = False
            elif word in NEGATIVE_WORDS:
                if negated:
                    pos_count += 1
                else:
                    neg_count += 1
                negated = False
            else:
                negated = False

        lexicon_score = (pos_count - neg_count) / max(pos_count + neg_count, 1)
        rating_score = (rating - 3) / 2
        combined = 0.4 * lexicon_score + 0.6 * rating_score

        if combined > 0.15:
            label = "positive"
        elif combined < -0.15:
            label = "negative"
        else:
            label = "neutral"

        confidence = min(abs(combined) * 2, 1.0)
        return {"sentiment": label, "score": round(combined, 3), "confidence": round(confidence, 3)}

    def _aspect_level_sentiment(self, text: str, aspect: str) -> Dict:
        sentences = re.split(r'[.!?]+', text)
        aspect_words = aspect.replace("_", " ").split()
        relevant = [s for s in sentences if any(w in s for w in aspect_words)]
        if not relevant:
            relevant = [text]

        combined_text = " ".join(relevant)
        words = re.findall(r'\b\w+\b', combined_text)
        pos = sum(1 for w in words if w in POSITIVE_WORDS)
        neg = sum(1 for w in words if w in NEGATIVE_WORDS)
        score = (pos - neg) / max(pos + neg, 1)

        if score > 0.1:
            label = "positive"
        elif score < -0.1:
            label = "negative"
        else:
            label = "neutral"

        return {
            "aspect": aspect,
            "sentiment": label,
            "score": round(score, 3),
            "confidence": round(min(abs(score) * 2, 1.0), 3),
        }


def create_app():
    return SentimentAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.SENTIMENT_AGENT_PORT)
