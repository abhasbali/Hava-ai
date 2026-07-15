"""Product Resolution Agent - Product Catalog Specialist."""
from typing import Dict
from backend.agents.base import BaseAgent
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.config import get_settings

settings = get_settings()

HAVELLS_PRODUCT_ONTOLOGY = {
    "Fans": {
        "Ceiling Fans": ["ceiling fan", "fan", "BLDC fan", "decorative fan"],
        "Exhaust Fans": ["exhaust fan", "ventilation fan", "bathroom fan"],
        "Table Fans": ["table fan", "desk fan", "portable fan"],
        "Pedestal Fans": ["pedestal fan", "stand fan", "tower fan"],
    },
    "Water Solutions": {
        "Water Heaters": ["water heater", "geyser", "instant heater", "storage heater"],
        "Water Purifiers": ["water purifier", "RO", "UV filter", "water filter"],
    },
    "Kitchen Appliances": {
        "Mixer Grinders": ["mixer grinder", "mixer", "grinder", "blender", "juicer"],
        "Irons": ["iron", "steam iron", "dry iron", "press"],
        "Toasters": ["toaster", "sandwich maker", "grill"],
    },
    "Lighting": {
        "LED Lights": ["LED", "panel light", "downlight", "bulb"],
        "Battens": ["batten", "tube light", "CFL"],
        "Decorative Lights": ["chandelier", "spotlight", "wall light"],
    },
    "Air Comfort": {
        "Air Purifiers": ["air purifier", "HEPA", "air cleaner"],
        "Air Coolers": ["air cooler", "evaporative cooler", "desert cooler"],
    },
    "Wires & Cables": {
        "House Wires": ["wire", "cable", "house wire", "electrical wire"],
        "Industrial Cables": ["industrial cable", "power cable"],
    },
}


class ProductResolutionAgent(BaseAgent):
    def __init__(self):
        super().__init__("product_resolution_agent", settings.PRODUCT_RESOLUTION_AGENT_PORT)
        self._build_alias_index()

    def _build_alias_index(self):
        self._alias_map = {}
        for category, subcats in HAVELLS_PRODUCT_ONTOLOGY.items():
            for subcat, aliases in subcats.items():
                for alias in aliases:
                    self._alias_map[alias.lower()] = {
                        "category": category,
                        "subcategory": subcat,
                    }

    def get_agent_card(self) -> AgentCard:
        return AgentCard(
            name="product_resolution_agent",
            version="1.0.0",
            description="Resolves products to Havells catalog, maps aliases and SKUs",
            persona="Product Catalog Specialist",
            capabilities=["product_resolution", "alias_mapping", "sku_resolution", "category_mapping"],
            knowledge=["Product Ontology", "SKU Formats", "Havells Catalog"],
            memory=["product_ontology"],
            context=["product_id", "product_title", "review_text"],
            supported_tasks=["resolve_product", "map_category", "get_ontology"],
            tools=["product_metadata_mcp"],
            a2a_endpoint=f"http://product-resolution-agent:{settings.PRODUCT_RESOLUTION_AGENT_PORT}",
            health_endpoint=f"http://product-resolution-agent:{settings.PRODUCT_RESOLUTION_AGENT_PORT}/health",
            metrics_endpoint=f"http://product-resolution-agent:{settings.PRODUCT_RESOLUTION_AGENT_PORT}/metrics",
        )

    async def process_task(self, message: A2AMessage) -> A2AResponse:
        task = message.task
        payload = message.payload
        if task == "resolve_product":
            return await self._resolve(message, payload)
        elif task == "map_category":
            return await self._map_cat(message, payload)
        elif task == "get_ontology":
            return self.make_response(message, {"ontology": HAVELLS_PRODUCT_ONTOLOGY})
        return self.make_response(message, {"error": f"Unknown: {task}"}, TaskStatus.FAILED)

    async def _resolve(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        title = (payload.get("product_title") or "").lower()
        text = (payload.get("review_text") or "").lower()
        combined = f"{title} {text}"

        best_match = None
        for alias, mapping in self._alias_map.items():
            if alias in combined:
                if best_match is None or len(alias) > len(best_match.get("alias", "")):
                    best_match = {**mapping, "alias": alias}

        if best_match:
            return self.make_response(message, {
                "resolved": True,
                "havells_category": best_match["category"],
                "havells_subcategory": best_match["subcategory"],
                "matched_alias": best_match["alias"],
            }, confidence=0.85)
        return self.make_response(message, {
            "resolved": False,
            "havells_category": "General Appliances",
            "havells_subcategory": "Other",
        }, confidence=0.3)

    async def _map_cat(self, message: A2AMessage, payload: Dict) -> A2AResponse:
        reviews = payload.get("reviews", [])
        for r in reviews:
            title = (r.get("product_title") or "").lower()
            text = (r.get("review_text") or "").lower()
            combined = f"{title} {text}"
            best = None
            for alias, mapping in self._alias_map.items():
                if alias in combined:
                    if best is None or len(alias) > len(best.get("alias", "")):
                        best = {**mapping, "alias": alias}
            if best:
                r["havells_category"] = best["category"]
                r["havells_subcategory"] = best["subcategory"]
            else:
                r["havells_category"] = r.get("havells_category", "General Appliances")
                r["havells_subcategory"] = "Other"
        return self.make_response(message, {"reviews": reviews, "mapped_count": len(reviews)})


def create_app():
    return ProductResolutionAgent().app

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(create_app(), host="0.0.0.0", port=settings.PRODUCT_RESOLUTION_AGENT_PORT)
