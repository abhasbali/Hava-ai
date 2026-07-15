"""Report Generation Agent - Executive Business Analyst."""
from typing import Dict
from datetime import datetime
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()


class ReportAgent(BaseAgent):
    def __init__(self):
        super().__init__("report_agent", settings.REPORT_AGENT_PORT)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="report_agent",
            version="1.0.0",
            description="Generates executive summaries, product reports, and insight documents",
            persona="Executive Business Analyst",
            capabilities=["executive_summary", "product_report", "chart_data", "insight_generation"],
            knowledge=["Business Analytics", "Report Writing", "Data Visualization"],
            memory=["report_history"],
            context=["analysis_results", "trends", "recommendations"],
            supported_tasks=["generate_summary", "generate_product_report", "generate_chart_data"],
            tools=["visualization_mcp", "duckdb_mcp"],
            a2a_endpoint=f"http://report-agent:{settings.REPORT_AGENT_PORT}",
            health_endpoint=f"http://report-agent:{settings.REPORT_AGENT_PORT}/health",
            metrics_endpoint=f"http://report-agent:{settings.REPORT_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "generate_summary":
            return await self._summary(message, payload)
        elif task == "generate_product_report":
            return await self._product_report(message, payload)
        elif task == "generate_chart_data":
            return await self._chart_data(message, payload)
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _summary(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        trends = payload.get("trends", [])
        root_causes = payload.get("root_causes", [])
        recommendations = payload.get("recommendations", [])
        total_reviews = payload.get("total_reviews", 0)

        growing = [t for t in trends if t.get("direction") == "growing"]
        critical_recs = [r for r in recommendations if r.get("priority") == "critical"]

        summary = {
            "title": "HAVA Customer Voice Intelligence Report",
            "generated_at": datetime.utcnow().isoformat(),
            "overview": {
                "total_reviews_analyzed": total_reviews,
                "aspects_tracked": len(trends),
                "growing_concerns": len(growing),
                "root_causes_identified": len(root_causes),
                "recommendations": len(recommendations),
                "critical_actions": len(critical_recs),
            },
            "key_findings": [],
            "growing_concerns": [{"aspect": t["aspect"], "mentions": t.get("total_mentions", 0)} for t in growing],
            "top_root_causes": [
                {"cluster": rc["cluster"], "complaints": rc.get("complaint_count", 0), "causes": rc.get("probable_causes", [])}
                for rc in root_causes[:5]
            ],
            "priority_actions": [
                {"title": r["title"], "priority": r["priority"]}
                for r in critical_recs[:5]
            ],
        }

        for t in growing[:3]:
            summary["key_findings"].append(
                f"{t['aspect'].replace('_', ' ').title()} complaints are growing with {t.get('total_mentions', 0)} mentions"
            )

        return self.make_response(message, {"summary": summary})

    async def _product_report(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        product_id = payload.get("product_id", "")
        reviews = [r for r in payload.get("reviews", []) if r.get("product_id") == product_id]

        if not reviews:
            return self.make_response(message, {
                "report": None,
                "message": "Insufficient evidence available.",
            }, confidence=0.0)

        ratings = [r.get("rating", 3) for r in reviews]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0
        from collections import Counter
        aspects = Counter()
        for r in reviews:
            for a in r.get("discovered_aspects", []):
                aspects[a if isinstance(a, str) else a.get("aspect", "")] += 1

        report = {
            "product_id": product_id,
            "review_count": len(reviews),
            "avg_rating": round(avg_rating, 2),
            "rating_distribution": dict(Counter(int(r) for r in ratings)),
            "top_aspects": dict(aspects.most_common(10)),
            "positive_count": sum(1 for r in reviews if r.get("rating", 3) >= 4),
            "negative_count": sum(1 for r in reviews if r.get("rating", 3) <= 2),
        }
        return self.make_response(message, {"report": report})

    async def _chart_data(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        chart_type = payload.get("chart_type", "sentiment_timeline")
        reviews = payload.get("reviews", [])
        trends = payload.get("trends", [])

        if chart_type == "sentiment_timeline":
            from collections import defaultdict
            timeline = defaultdict(lambda: {"positive": 0, "negative": 0, "neutral": 0})
            for r in reviews:
                d = str(r.get("review_date", ""))[:7]
                if not d:
                    continue
                sent = r.get("sentiment", {})
                label = sent.get("sentiment", "neutral") if isinstance(sent, dict) else "neutral"
                timeline[d][label] += 1
            data = [{"month": k, **v} for k, v in sorted(timeline.items())]
            return self.make_response(message, {"chart_data": data, "chart_type": chart_type})

        elif chart_type == "aspect_distribution":
            from collections import Counter
            aspects = Counter()
            for r in reviews:
                for a in r.get("discovered_aspects", []):
                    aspects[a if isinstance(a, str) else a.get("aspect", "")] += 1
            data = [{"aspect": a, "count": c} for a, c in aspects.most_common(15)]
            return self.make_response(message, {"chart_data": data, "chart_type": chart_type})

        elif chart_type == "complaint_heatmap":
            from collections import defaultdict
            heatmap = defaultdict(lambda: defaultdict(int))
            for r in reviews:
                cat = r.get("havells_category", "Other")
                for a in r.get("discovered_aspects", []):
                    asp = a if isinstance(a, str) else a.get("aspect", "")
                    if r.get("rating", 3) <= 2:
                        heatmap[cat][asp] += 1
            data = [{"category": cat, "aspect": asp, "count": cnt}
                    for cat, aspects in heatmap.items()
                    for asp, cnt in aspects.items()]
            return self.make_response(message, {"chart_data": data, "chart_type": chart_type})

        return self.make_response(message, {"chart_data": [], "chart_type": chart_type})


def create_app():
    return ReportAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.REPORT_AGENT_PORT)
