"""Memory Manager - Short-term, Long-term, Semantic, and Knowledge memory."""
from typing import Dict, Any, Optional, List
from datetime import datetime
import json


class MemoryManager:
    """Manages all memory types for HAVA agents."""

    def __init__(self):
        self._short_term: Dict[str, Dict[str, Any]] = {}
        self._long_term: Dict[str, Dict[str, Any]] = {}
        self._semantic: Dict[str, List[float]] = {}
        self._knowledge: Dict[str, Dict[str, Any]] = {}

    # Short-term: current workflow, conversation, execution state
    def set_short_term(self, key: str, value: Any, workflow_id: Optional[str] = None):
        ns = workflow_id or "global"
        if ns not in self._short_term:
            self._short_term[ns] = {}
        self._short_term[ns][key] = {
            "value": value,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def get_short_term(self, key: str, workflow_id: Optional[str] = None) -> Any:
        ns = workflow_id or "global"
        entry = self._short_term.get(ns, {}).get(key)
        return entry["value"] if entry else None

    def clear_short_term(self, workflow_id: Optional[str] = None):
        ns = workflow_id or "global"
        self._short_term.pop(ns, None)

    # Long-term: historical insights, complaint trends, aspect evolution
    def set_long_term(self, key: str, value: Any):
        self._long_term[key] = {
            "value": value,
            "timestamp": datetime.utcnow().isoformat(),
            "access_count": 0,
        }

    def get_long_term(self, key: str) -> Any:
        entry = self._long_term.get(key)
        if entry:
            entry["access_count"] += 1
            return entry["value"]
        return None

    # Semantic: Qdrant-backed in production
    def store_embedding(self, key: str, embedding: List[float]):
        self._semantic[key] = embedding

    def get_embedding(self, key: str) -> Optional[List[float]]:
        return self._semantic.get(key)

    # Knowledge: Neo4j-backed in production
    def store_knowledge(self, entity: str, relations: Dict[str, Any]):
        self._knowledge[entity] = {
            "relations": relations,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def get_knowledge(self, entity: str) -> Optional[Dict[str, Any]]:
        entry = self._knowledge.get(entity)
        return entry["relations"] if entry else None

    def get_context(self, workflow_id: str) -> Dict[str, Any]:
        """Build full context for an agent."""
        return {
            "workflow_state": self.get_short_term("state", workflow_id),
            "conversation": self.get_short_term("conversation", workflow_id),
            "previous_outputs": self.get_short_term("outputs", workflow_id),
            "historical_insights": self.get_long_term("insights"),
            "complaint_trends": self.get_long_term("trends"),
        }


memory_manager = MemoryManager()
