"""A2A Protocol - Agent-to-Agent Communication Layer."""
import httpx
import asyncio
import time
from typing import Dict, Optional, Any
from backend.app.schemas.a2a import A2AMessage, A2AResponse, AgentCard, TaskStatus
from backend.app.core.logging import setup_logging

logger = setup_logging("a2a.protocol")


class A2AClient:
    """Client for sending A2A messages to agents."""

    def __init__(self, timeout: float = 120.0):
        self.timeout = timeout
        self._agent_registry: Dict[str, AgentCard] = {}

    def register_agent(self, card: AgentCard) -> None:
        self._agent_registry[card.name] = card
        logger.info(f"Registered agent: {card.name} at {card.a2a_endpoint}")

    def discover_agents(self) -> Dict[str, AgentCard]:
        return self._agent_registry.copy()

    def get_agent(self, name: str) -> Optional[AgentCard]:
        return self._agent_registry.get(name)

    async def send_task(self, message: A2AMessage) -> A2AResponse:
        agent = self._agent_registry.get(message.receiver)
        if not agent:
            return A2AResponse(
                workflow_id=message.workflow_id,
                trace_id=message.trace_id,
                task=message.task,
                sender=message.receiver,
                receiver=message.sender,
                status=TaskStatus.FAILED,
                errors=[f"Agent '{message.receiver}' not found in registry"],
            )
        start = time.time()
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    f"{agent.a2a_endpoint}/a2a/task",
                    json=message.model_dump(mode="json"),
                )
                resp.raise_for_status()
                result = A2AResponse(**resp.json())
                result.execution_time_ms = (time.time() - start) * 1000
                return result
        except Exception as e:
            logger.error(f"A2A send to {message.receiver} failed: {e}")
            if message.retry_count < message.max_retries:
                message.retry_count += 1
                logger.info(f"Retrying ({message.retry_count}/{message.max_retries})")
                await asyncio.sleep(1.0 * message.retry_count)
                return await self.send_task(message)
            return A2AResponse(
                workflow_id=message.workflow_id,
                trace_id=message.trace_id,
                task=message.task,
                sender=message.receiver,
                receiver=message.sender,
                status=TaskStatus.FAILED,
                errors=[str(e)],
                execution_time_ms=(time.time() - start) * 1000,
            )

    async def check_health(self, agent_name: str) -> Dict[str, Any]:
        agent = self._agent_registry.get(agent_name)
        if not agent:
            return {"status": "unknown", "error": "Agent not registered"}
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(agent.health_endpoint)
                return resp.json()
        except Exception as e:
            return {"status": "unhealthy", "error": str(e)}

    async def get_metrics(self, agent_name: str) -> Dict[str, Any]:
        agent = self._agent_registry.get(agent_name)
        if not agent:
            return {}
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(agent.metrics_endpoint)
                return resp.json()
        except Exception as e:
            return {"error": str(e)}


a2a_client = A2AClient()
