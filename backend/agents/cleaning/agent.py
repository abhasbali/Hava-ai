"""Review Cleaning Agent - NLP Preprocessing Specialist."""
import re
import unicodedata
from typing import Dict, List, Any
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()

SPAM_INDICATORS = [
    r"buy now", r"click here", r"visit my", r"check out my",
    r"free gift", r"\.com/", r"bit\.ly", r"promo code",
]

EMOJI_PATTERN = re.compile(
    "[\U00010000-\U0010ffff"
    "\U00002702-\U000027B0"
    "\U000024C2-\U0001F251"
    "\U0001f926-\U0001f937"
    "\u200d\u2640-\u2642]+",
    flags=re.UNICODE,
)


class CleaningAgent(BaseAgent):
    def __init__(self):
        super().__init__("cleaning_agent", settings.CLEANING_AGENT_PORT)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="cleaning_agent",
            version="1.0.0",
            description="Cleans and preprocesses review text with language detection, spam filtering, and normalization",
            persona="NLP Preprocessing Specialist",
            capabilities=[
                "language_detection", "spam_detection", "text_normalization",
                "emoji_processing", "typo_correction",
            ],
            knowledge=["Language Detection", "Spam Detection", "Normalization", "Emoji Processing"],
            memory=["cleaning_rules", "spam_patterns"],
            context=["review_batch", "cleaning_config"],
            supported_tasks=["clean_reviews", "detect_spam", "detect_language"],
            tools=["cleaning_mcp"],
            a2a_endpoint=f"http://cleaning-agent:{settings.CLEANING_AGENT_PORT}",
            health_endpoint=f"http://cleaning-agent:{settings.CLEANING_AGENT_PORT}/health",
            metrics_endpoint=f"http://cleaning-agent:{settings.CLEANING_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload

        if task == "clean_reviews":
            return await self._clean_reviews(message, payload)
        elif task == "detect_spam":
            return await self._detect_spam(message, payload)
        elif task == "detect_language":
            return await self._detect_language(message, payload)
        return self.make_response(message, {"error": f"Unknown task: {task}"}, TaskStatus.FAILED)

    async def _clean_reviews(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        cleaned = []
        spam_count = 0

        for review in reviews:
            text = review.get("review_text", "")
            is_spam = self._check_spam(text)
            if is_spam:
                spam_count += 1
                review["is_spam"] = True
                continue

            cleaned_text = self._clean_text(text)
            lang = self._simple_language_detect(cleaned_text)

            review["cleaned_text"] = cleaned_text
            review["language"] = lang
            review["is_spam"] = False
            cleaned.append(review)

        return self.make_response(message, {
            "reviews": cleaned,
            "total": len(reviews),
            "cleaned_count": len(cleaned),
            "spam_count": spam_count,
        })

    async def _detect_spam(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        text = payload.get("text", "")
        is_spam = self._check_spam(text)
        return self.make_response(message, {"is_spam": is_spam})

    async def _detect_language(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        text = payload.get("text", "")
        lang = self._simple_language_detect(text)
        return self.make_response(message, {"language": lang})

    def _clean_text(self, text: str) -> str:
        if not text:
            return ""
        text = unicodedata.normalize("NFKD", text)
        text = EMOJI_PATTERN.sub(lambda m: f" {m.group()} ", text)
        text = re.sub(r"<[^>]+>", "", text)
        text = re.sub(r"https?://\S+", "", text)
        text = re.sub(r"\s+", " ", text)
        text = text.strip()
        return text

    def _check_spam(self, text: str) -> bool:
        if not text:
            return True
        if len(text.strip()) < 10:
            return True
        lower = text.lower()
        for pattern in SPAM_INDICATORS:
            if re.search(pattern, lower):
                return True
        if len(set(text.split())) / max(len(text.split()), 1) < 0.3:
            return True
        return False

    def _simple_language_detect(self, text: str) -> str:
        ascii_ratio = sum(1 for c in text if ord(c) < 128) / max(len(text), 1)
        if ascii_ratio > 0.85:
            return "en"
        return "unknown"


def create_app():
    agent = CleaningAgent()
    return agent.app

if __name__ == "__main__":
    import uvicorn
    app = create_app()
    uvicorn.run(app, host="0.0.0.0", port=settings.CLEANING_AGENT_PORT)
