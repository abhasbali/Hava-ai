"""Base Agent - All agents inherit from this."""
import time
import uuid
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from backend.app.schemas.a2a import (
    A2AMessage, A2AResponse, AgentCard, TaskStatus
)
from backend.app.core.logging import setup_logging


class BaseAgent(ABC):
    """Base class for all HAVA agents."""

    def __init__(self, name: str, port: int):
        self.name = name
        self.port = port
        self.logger = setup_logging(f"agent.{name}")
        self._metrics = {
            "total_tasks": 0,
            "completed_tasks": 0,
            "failed_tasks": 0,
            "avg_latency_ms": 0.0,
            "total_latency_ms": 0.0,
        }
        self._memory: Dict[str, Any] = {
            "short_term": {},
            "long_term": {},
        }
        self.app = self._create_app()

    def _create_app(self) -> FastAPI:
        app = FastAPI(title=f"HAVA {self.name}", version="1.0.0")
        app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_methods=["*"],
            allow_headers=["*"],
        )

        @app.get("/health")
        async def health():
            return {
                "status": "healthy",
                "agent": self.name,
                "timestamp": datetime.utcnow().isoformat(),
            }

        @app.get("/metrics")
        async def metrics():
            return self._metrics

        @app.get("/agent-card")
        async def agent_card():
            return self.get_agent_card().model_dump()

        @app.post("/a2a/task")
        async def handle_task(message: A2AMessage):
            return await self._handle_a2a_task(message)

        return app

    async def _handle_a2a_task(self, message: A2AMessage) -> A2AResponse:
        start = time.time()
        self._metrics["total_tasks"] += 1
        self.logger.info(
            f"Received task: {message.task} from {message.sender} "
            f"[workflow={message.workflow_id}]"
        )
        try:
            result = await self.process_task(message)
            elapsed = (time.time() - start) * 1000
            self._metrics["completed_tasks"] += 1
            self._metrics["total_latency_ms"] += elapsed
            self._metrics["avg_latency_ms"] = (
                self._metrics["total_latency_ms"] / self._metrics["completed_tasks"]
            )
            result.execution_time_ms = elapsed
            return result
        except Exception as e:
            elapsed = (time.time() - start) * 1000
            self._metrics["failed_tasks"] += 1
            self.logger.error(f"Task failed: {e}", exc_info=True)
            return A2AResponse(
                workflow_id=message.workflow_id,
                trace_id=message.trace_id,
                task=message.task,
                sender=self.name,
                receiver=message.sender,
                status=TaskStatus.FAILED,
                errors=[str(e)],
                execution_time_ms=elapsed,
            )

    @abstractmethod
    async def process_task(self, message: A2AMessage) -> A2AResponse:
        pass

    @abstractmethod
    def get_agent_card(self) -> AgentCard:
        pass

    def update_memory(self, key: str, value: Any, term: str = "short_term"):
        self._memory[term][key] = value

    def get_memory(self, key: str, term: str = "short_term") -> Any:
        return self._memory[term].get(key)

    def make_response(
        self,
        message: A2AMessage,
        payload: Dict[str, Any],
        status: TaskStatus = TaskStatus.COMPLETED,
        confidence: float = 1.0,
        evidence: Optional[List[Dict]] = None,
    ) -> A2AResponse:
        return A2AResponse(
            workflow_id=message.workflow_id,
            trace_id=message.trace_id,
            task=message.task,
            sender=self.name,
            receiver=message.sender,
            status=status,
            payload=payload,
            confidence=confidence,
            evidence=evidence or [],
        )
