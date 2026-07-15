"""Trend Intelligence Agent - Business Intelligence Analyst."""
from collections import defaultdict
from datetime import datetime
from typing import Dict, List
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()


class TrendAgent(BaseAgent):
    def __init__(self):
        super().__init__("trend_agent", settings.TREND_AGENT_PORT)
        self._historical: Dict[str, List] = {}

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="trend_agent",
            version="1.0.0",
            description="Detects complaint trends, spikes, seasonality, and emerging patterns",
            persona="Business Intelligence Analyst",
            capabilities=[
                "trend_detection", "spike_detection", "seasonality_analysis",
                "complaint_growth", "complaint_decline", "emerging_trends",
            ],
            knowledge=["Time Series", "Anomaly Detection", "Statistical Analysis"],
            memory=["historical_trends"],
            context=["time_window", "aspects", "products"],
            supported_tasks=["detect_trends", "detect_spikes", "get_trend_summary"],
            tools=["duckdb_mcp", "statistics_mcp"],
            a2a_endpoint=f"http://trend-agent:{settings.TREND_AGENT_PORT}",
            health_endpoint=f"http://trend-agent:{settings.TREND_AGENT_PORT}/health",
            metrics_endpoint=f"http://trend-agent:{settings.TREND_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "detect_trends":
            return await self._detect(message, payload)
        elif task == "detect_spikes":
            return await self._spikes(message, payload)
        elif task == "get_trend_summary":
            return await self._summary(message, payload)
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _detect(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        aspect_timeline = defaultdict(lambda: defaultdict(int))
        aspect_sentiment = defaultdict(lambda: defaultdict(list))

        for review in reviews:
            date_str = review.get("review_date", "")
            try:
                if date_str:
                    dt = datetime.fromisoformat(str(date_str).replace("Z", ""))
                    month_key = dt.strftime("%Y-%m")
                else:
                    continue
            except (ValueError, TypeError):
                continue

            for asp in review.get("discovered_aspects", review.get("aspects", [])):
                aspect_name = asp if isinstance(asp, str) else asp.get("aspect", "")
                aspect_timeline[aspect_name][month_key] += 1
                sentiment = review.get("sentiment", {})
                if isinstance(sentiment, dict):
                    aspect_sentiment[aspect_name][month_key].append(
                        sentiment.get("score", 0)
                    )

        trends = []
        for aspect, timeline in aspect_timeline.items():
            sorted_months = sorted(timeline.keys())
            if len(sorted_months) < 2:
                direction = "insufficient_data"
            else:
                recent = sum(timeline[m] for m in sorted_months[-2:])
                older = sum(timeline[m] for m in sorted_months[:-2]) or 1
                ratio = recent / older
                if ratio > 1.5:
                    direction = "growing"
                elif ratio < 0.5:
                    direction = "declining"
                elif len(sorted_months) <= 2 and recent > 5:
                    direction = "emerging"
                else:
                    direction = "stable"

            data_points = [{"month": m, "count": timeline[m]} for m in sorted_months]
            trends.append({
                "aspect": aspect,
                "direction": direction,
                "data_points": data_points,
                "total_mentions": sum(timeline.values()),
            })

        self._historical = {t["aspect"]: t["data_points"] for t in trends}
        self.update_memory("trends", trends, "long_term")

        trends.sort(key=lambda x: x["total_mentions"], reverse=True)
        return self.make_response(message, {"trends": trends, "aspects_tracked": len(trends)})

    async def _spikes(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        daily_counts = defaultdict(int)
        for r in reviews:
            d = r.get("review_date", "")
            if d:
                daily_counts[str(d)[:10]] += 1

        if not daily_counts:
            return self.make_response(message, {"spikes": []})

        vals = list(daily_counts.values())
        mean = sum(vals) / len(vals)
        std = (sum((v - mean) ** 2 for v in vals) / len(vals)) ** 0.5

        spikes = []
        for day, count in sorted(daily_counts.items()):
            if std > 0 and (count - mean) / std > 2.0:
                spikes.append({"date": day, "count": count, "z_score": round((count - mean) / std, 2)})

        return self.make_response(message, {"spikes": spikes, "mean_daily": round(mean, 1)})

    async def _summary(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        stored = self.get_memory("trends", "long_term") or []
        growing = [t for t in stored if t.get("direction") == "growing"]
        declining = [t for t in stored if t.get("direction") == "declining"]
        emerging = [t for t in stored if t.get("direction") == "emerging"]
        return self.make_response(message, {
            "growing": growing,
            "declining": declining,
            "emerging": emerging,
            "total_tracked": len(stored),
        })


def create_app():
    return TrendAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.TREND_AGENT_PORT)
