"""Review Ingestion Agent - Senior Data Engineer."""
import json
import uuid
from typing import Dict, Any
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()

CATEGORY_MAP = {
    "Home & Kitchen": "Home Appliances",
    "Tools & Home Improvement": "Electrical & Hardware",
    "Kitchen & Dining": "Kitchen Appliances",
    "Heating, Cooling & Air Quality": "Air Comfort",
    "Lighting & Ceiling Fans": "Lighting & Fans",
    "Small Appliances": "Small Appliances",
    "Large Appliances": "Large Appliances",
    "Water Heaters & Purifiers": "Water Solutions",
}


class IngestionAgent(BaseAgent):
    def __init__(self):
        super().__init__("ingestion_agent", settings.INGESTION_AGENT_PORT)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="ingestion_agent",
            version="1.0.0",
            description="Imports and normalizes customer review datasets from multiple sources",
            persona="Senior Data Engineer",
            capabilities=[
                "csv_ingestion", "json_ingestion", "parquet_ingestion",
                "amazon_reviews_import", "category_mapping",
            ],
            knowledge=["CSV", "JSON", "Parquet", "Amazon Reviews", "Flipkart Reviews"],
            memory=["imported_datasets", "ingestion_stats"],
            context=["source_format", "target_categories", "batch_size"],
            supported_tasks=[
                "ingest_reviews", "ingest_from_file", "map_categories",
                "get_ingestion_stats",
            ],
            tools=["filesystem_mcp", "dataset_loader_mcp"],
            dependencies=[],
            input_schema={"source": "str", "format": "str", "options": "dict"},
            output_schema={"review_count": "int", "products": "list", "status": "str"},
            a2a_endpoint=f"http://ingestion-agent:{settings.INGESTION_AGENT_PORT}",
            health_endpoint=f"http://ingestion-agent:{settings.INGESTION_AGENT_PORT}/health",
            metrics_endpoint=f"http://ingestion-agent:{settings.INGESTION_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload

        if task == "ingest_reviews":
            return await self._ingest_reviews(message, payload)
        elif task == "ingest_from_file":
            return await self._ingest_from_file(message, payload)
        elif task == "map_categories":
            return await self._map_categories(message, payload)
        elif task == "get_ingestion_stats":
            return self._get_stats(message)
        else:
            return self.make_response(
                message, {"error": f"Unknown task: {task}"}, TaskStatus.FAILED
            )

    async def _ingest_reviews(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        """Ingest reviews from the Amazon Reviews 2023 dataset."""
        import pandas as pd

        source = payload.get("source", "amazon")
        limit = payload.get("limit", 1000)
        category = payload.get("category", "Home_and_Kitchen")
        file_path = payload.get("file_path")

        reviews = []
        if file_path:
            try:
                if file_path.endswith(".jsonl") or file_path.endswith(".json"):
                    df = pd.read_json(file_path, lines=True, nrows=limit)
                elif file_path.endswith(".parquet"):
                    df = pd.read_parquet(file_path)
                    df = df.head(limit)
                elif file_path.endswith(".csv"):
                    df = pd.read_csv(file_path, nrows=limit)
                else:
                    return self.make_response(
                        message, {"error": f"Unsupported format"}, TaskStatus.FAILED
                    )

                for _, row in df.iterrows():
                    review = self._normalize_review(row.to_dict(), source, category)
                    if review:
                        reviews.append(review)
            except Exception as e:
                return self.make_response(
                    message, {"error": str(e)}, TaskStatus.FAILED
                )
        else:
            # Generate sample data structure for demo
            reviews = self._generate_sample_reviews(limit, category)

        self.update_memory("last_ingestion", {
            "count": len(reviews),
            "source": source,
            "category": category,
        })

        return self.make_response(
            message,
            {
                "reviews": reviews,
                "count": len(reviews),
                "source": source,
                "category": category,
            },
            confidence=0.95,
        )

    async def _ingest_from_file(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        return await self._ingest_reviews(message, payload)

    async def _map_categories(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        raw = payload.get("category", "")
        mapped = CATEGORY_MAP.get(raw, "General Appliances")
        return self.make_response(message, {"original": raw, "mapped": mapped})

    def _get_stats(self, message: A2AMessage) -> A2AResponse:
        stats = self.get_memory("last_ingestion") or {}
        return self.make_response(message, {"stats": stats})

    def _normalize_review(self, row: Dict, source: str, category: str) -> Dict:
        text = row.get("text") or row.get("reviewText") or row.get("review_text", "")
        if not text or len(str(text).strip()) < 10:
            return None

        review_id = row.get("review_id") or row.get("reviewerID", "") + "_" + str(
            row.get("asin", uuid.uuid4().hex[:8])
        )
        return {
            "review_id": str(review_id) if review_id else uuid.uuid4().hex,
            "product_id": str(row.get("asin") or row.get("parent_asin") or row.get("product_id", "")),
            "product_title": str(row.get("title") or row.get("product_title", "")),
            "rating": float(row.get("rating") or row.get("overall") or 3.0),
            "review_text": str(text),
            "review_title": str(row.get("title") or row.get("summary", "")),
            "reviewer_id": str(row.get("user_id") or row.get("reviewerID", "")),
            "verified_purchase": bool(row.get("verified_purchase") or row.get("verified", False)),
            "helpful_votes": int(row.get("helpful_vote") or row.get("helpful", 0)),
            "review_date": str(row.get("timestamp") or row.get("reviewTime") or row.get("date", "")),
            "source": source,
            "raw_category": category,
            "havells_category": CATEGORY_MAP.get(category.replace("_", " "), "General Appliances"),
        }

    def _generate_sample_reviews(self, limit: int, category: str) -> list:
        """Generate realistic sample reviews for demo purposes."""
        import random
        samples = [
            {"text": "The ceiling fan works great but makes a slight noise at high speed. Motor quality could be better.", "rating": 3, "title": "Decent fan", "aspect": "motor_noise"},
            {"text": "Water heater stopped working after 2 months. Very disappointed with the build quality.", "rating": 1, "title": "Poor quality", "aspect": "durability"},
            {"text": "Excellent air purifier! HEPA filter captures dust effectively. Room smells fresh.", "rating": 5, "title": "Amazing product", "aspect": "filter_quality"},
            {"text": "Mixer grinder jar cracked within a week. The plastic quality is terrible.", "rating": 1, "title": "Terrible build", "aspect": "material_quality"},
            {"text": "LED panel light is very bright and energy efficient. Perfect for my living room.", "rating": 5, "title": "Great lighting", "aspect": "energy_efficiency"},
            {"text": "The installation was difficult. Instruction manual is confusing and incomplete.", "rating": 2, "title": "Hard to install", "aspect": "installation"},
            {"text": "Customer service was helpful when my iron stopped heating. Got a replacement quickly.", "rating": 4, "title": "Good service", "aspect": "customer_service"},
            {"text": "Fan wobbles after a month of use. Balance seems off. Not safe for kids room.", "rating": 2, "title": "Safety concern", "aspect": "safety"},
            {"text": "The water purifier TDS levels are maintained perfectly. RO+UV combo is worth the price.", "rating": 5, "title": "Pure water", "aspect": "performance"},
            {"text": "Remote control stopped working in 3 weeks. Battery compartment design is flawed.", "rating": 2, "title": "Remote issue", "aspect": "accessories"},
            {"text": "Extremely noisy exhaust fan. Cannot use it at night. Vibration is also excessive.", "rating": 1, "title": "Too noisy", "aspect": "noise"},
            {"text": "The copper winding motor is amazing. No heating even after 12 hours of use.", "rating": 5, "title": "Powerful motor", "aspect": "motor_quality"},
            {"text": "Paint on the fan started peeling after 6 months. Looks ugly now.", "rating": 2, "title": "Paint peeling", "aspect": "finish_quality"},
            {"text": "Energy consumption is very low compared to old fan. Saves on electricity bill.", "rating": 4, "title": "Energy saver", "aspect": "energy_efficiency"},
            {"text": "Delivery was damaged. Box was crushed and product had scratches. Packaging needs improvement.", "rating": 1, "title": "Damaged delivery", "aspect": "packaging"},
        ]
        reviews = []
        for i in range(min(limit, 500)):
            s = samples[i % len(samples)]
            reviews.append({
                "review_id": f"demo_{uuid.uuid4().hex[:8]}",
                "product_id": f"PROD_{random.randint(1000, 9999)}",
                "product_title": f"Havells {random.choice(['Velocity', 'Sprint', 'Aqua', 'Bloom', 'Fusion', 'MaxLife'])} {random.choice(['Fan', 'Heater', 'Purifier', 'Grinder', 'Light', 'Iron'])}",
                "rating": float(s["rating"]),
                "review_text": s["text"],
                "review_title": s["title"],
                "reviewer_id": f"user_{uuid.uuid4().hex[:6]}",
                "verified_purchase": random.random() > 0.2,
                "helpful_votes": random.randint(0, 50),
                "review_date": f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
                "source": "amazon",
                "raw_category": category,
                "havells_category": CATEGORY_MAP.get(category.replace("_", " "), "Home Appliances"),
            })
        return reviews


def create_app():
    agent = IngestionAgent()
    return agent.app


if __name__ == "__main__":
    import uvicorn
    app = create_app()
    uvicorn.run(app, host="0.0.0.0", port=settings.INGESTION_AGENT_PORT)
