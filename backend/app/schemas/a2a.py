"""A2A Protocol message schemas."""
from pydantic import BaseModel, Field
from typing import Any, Optional, List, Dict
from datetime import datetime
from enum import Enum
import uuid


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class A2AMessage(BaseModel):
    workflow_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    trace_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    task: str
    sender: str
    receiver: str
    context: Dict[str, Any] = Field(default_factory=dict)
    payload: Dict[str, Any] = Field(default_factory=dict)
    confidence: float = 1.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    status: TaskStatus = TaskStatus.PENDING
    parent_task_id: Optional[str] = None
    retry_count: int = 0
    max_retries: int = 3


class A2AResponse(BaseModel):
    workflow_id: str
    trace_id: str
    task: str
    sender: str
    receiver: str
    status: TaskStatus
    payload: Dict[str, Any] = Field(default_factory=dict)
    confidence: float = 1.0
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    execution_time_ms: float = 0.0
    evidence: List[Dict[str, Any]] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)


class AgentCard(BaseModel):
    name: str
    version: str = "1.0.0"
    description: str
    persona: str
    capabilities: List[str]
    knowledge: List[str]
    memory: List[str]
    context: List[str]
    supported_tasks: List[str]
    tools: List[str]
    dependencies: List[str] = Field(default_factory=list)
    input_schema: Dict[str, Any] = Field(default_factory=dict)
    output_schema: Dict[str, Any] = Field(default_factory=dict)
    a2a_endpoint: str
    health_endpoint: str
    metrics_endpoint: str


class GroundedResponse(BaseModel):
    answer: str
    supporting_review_ids: List[str] = Field(default_factory=list)
    supporting_quotes: List[str] = Field(default_factory=list)
    evidence_count: int = 0
    confidence_score: float = 0.0
    supporting_products: List[str] = Field(default_factory=list)
    supporting_time_period: Optional[str] = None
    verified: bool = False
    insufficient_evidence: bool = False
