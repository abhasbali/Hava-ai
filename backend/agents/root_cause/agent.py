"""Root Cause Analysis Agent - Manufacturing Quality Engineer."""
from collections import defaultdict, Counter
import re
from typing import Dict
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()


class RootCauseAgent(BaseAgent):
    def __init__(self):
        super().__init__("root_cause_agent", settings.ROOT_CAUSE_AGENT_PORT)

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="root_cause_agent",
            version="1.0.0",
            description="Clusters complaints and generates probable root causes grounded in evidence",
            persona="Manufacturing Quality Engineer",
            capabilities=["complaint_clustering", "root_cause_inference", "failure_mode_analysis"],
            knowledge=["Quality Engineering", "FMEA", "5-Why Analysis", "Pareto Analysis"],
            memory=["root_cause_history"],
            context=["complaints", "aspects", "products"],
            supported_tasks=["analyze_root_causes", "cluster_complaints", "get_failure_modes"],
            tools=["statistics_mcp", "neo4j_mcp"],
            a2a_endpoint=f"http://root-cause-agent:{settings.ROOT_CAUSE_AGENT_PORT}",
            health_endpoint=f"http://root-cause-agent:{settings.ROOT_CAUSE_AGENT_PORT}/health",
            metrics_endpoint=f"http://root-cause-agent:{settings.ROOT_CAUSE_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "analyze_root_causes":
            return await self._analyze(message, payload)
        elif task == "cluster_complaints":
            return await self._cluster(message, payload)
        elif task == "get_failure_modes":
            return await self._failure_modes(message, payload)
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _analyze(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        complaints = [r for r in reviews if r.get("rating", 5) <= 2 or
                      r.get("sentiment", {}).get("sentiment") == "negative"]

        if not complaints:
            return self.make_response(message, {
                "root_causes": [],
                "message": "Insufficient evidence available.",
            }, confidence=0.0)

        # Cluster by aspect co-occurrence
        aspect_complaints = defaultdict(list)
        for c in complaints:
            aspects = c.get("discovered_aspects", c.get("aspects", []))
            for asp in aspects:
                name = asp if isinstance(asp, str) else asp.get("aspect", "")
                if name:
                    aspect_complaints[name].append(c)

        root_causes = []
        CAUSE_MAP = {
            "noise_vibration": ["Bearing wear or misalignment", "Loose blade mounting", "Motor imbalance", "Resonance at specific RPM"],
            "heating_issues": ["Insufficient thermal dissipation", "Overloaded motor windings", "Poor ventilation design", "Incorrect wire gauge"],
            "durability": ["Substandard material grade", "Inadequate stress testing", "Poor injection molding parameters", "Assembly defects"],
            "motor_quality": ["Winding insulation failure", "Bearing quality issues", "Rotor-stator air gap variance", "Supply voltage sensitivity"],
            "installation": ["Unclear instruction documentation", "Non-standard mounting holes", "Missing hardware in package", "Complex wiring requirements"],
            "customer_service": ["Response time SLA gaps", "Insufficient spare parts inventory", "Technician skill gaps", "Warranty process friction"],
            "safety": ["Insulation class mismatch", "Grounding design deficiency", "Overheating protection absence", "Inadequate IP rating"],
            "finish_coating": ["Paint adhesion failure", "Corrosion-prone base material", "Insufficient surface preparation", "Environmental exposure sensitivity"],
            "water_leakage": ["O-ring seal degradation", "Joint welding defects", "Thermal expansion mismatch", "Pressure regulation failure"],
            "performance": ["Aerodynamic inefficiency", "Under-spec motor for application", "Power factor issues", "Component aging acceleration"],
            "energy_efficiency": ["Motor efficiency class below spec", "Power factor degradation", "Standby power consumption", "Inverter control inefficiency"],
        }

        for aspect, related_complaints in sorted(
            aspect_complaints.items(), key=lambda x: len(x[1]), reverse=True
        ):
            causes = CAUSE_MAP.get(aspect, [
                f"Design review needed for {aspect.replace('_', ' ')}",
                f"Quality control gap in {aspect.replace('_', ' ')} area",
            ])
            evidence_samples = [
                {"review_id": c.get("review_id"), "text": c.get("review_text", "")[:200]}
                for c in related_complaints[:5]
            ]
            root_causes.append({
                "cluster": aspect,
                "complaint_count": len(related_complaints),
                "probable_causes": causes[:3],
                "confidence": round(min(len(related_complaints) / max(len(complaints), 1) * 2, 0.95), 3),
                "evidence": evidence_samples,
            })

        return self.make_response(message, {
            "root_causes": root_causes,
            "total_complaints": len(complaints),
            "clusters_found": len(root_causes),
        }, confidence=0.75, evidence=[e for rc in root_causes for e in rc["evidence"][:2]])

    async def _cluster(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        return await self._analyze(message, payload)

    async def _failure_modes(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        root_causes = self.get_memory("root_causes", "long_term") or []
        return self.make_response(message, {"failure_modes": root_causes})


def create_app():
    return RootCauseAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.ROOT_CAUSE_AGENT_PORT)
