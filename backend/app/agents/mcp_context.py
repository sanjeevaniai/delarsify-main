"""Model Context Protocol (MCP) for agent communication.

This module implements a context sharing protocol that allows
the 3 agents to communicate and share information.
"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Any
from enum import Enum
import json


class AgentRole(str, Enum):
    """Agent roles in the system."""
    MEDICAL_KNOWLEDGE = "medical_knowledge"
    PATIENT_CONTEXT = "patient_context"
    RECOMMENDATION = "recommendation"
    ORCHESTRATOR = "orchestrator"


class MessageType(str, Enum):
    """Types of messages between agents."""
    QUERY = "query"  # Request for information
    RESPONSE = "response"  # Response to a query
    CONTEXT_UPDATE = "context_update"  # Update shared context
    HANDOFF = "handoff"  # Hand off to another agent


@dataclass
class AgentMessage:
    """Message passed between agents."""
    sender: AgentRole
    receiver: AgentRole
    message_type: MessageType
    content: str
    data: dict = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    correlation_id: str = ""  # Links related messages


@dataclass
class MCPContext:
    """Shared context for multi-agent communication.

    This is the central context object that gets passed between agents
    and accumulates information during a conversation turn.
    """
    # User information
    user_id: str
    user_role: str = "survivor"  # survivor, caregiver, clinician, researcher

    # Original request
    original_query: str = ""

    # Retrieved knowledge (from Medical Knowledge Agent)
    retrieved_documents: list = field(default_factory=list)
    knowledge_summary: str = ""
    evidence_level: str = ""
    confidence_score: float = 0.0

    # Patient context (from Patient Context Agent)
    patient_profile: dict = field(default_factory=dict)
    patient_history: list = field(default_factory=list)
    relevant_symptoms: list = field(default_factory=list)
    patient_memory_summary: str = ""

    # Recommendation context (from Recommendation Agent)
    personalized_insights: list = field(default_factory=list)
    recommendations: list = field(default_factory=list)
    follow_up_questions: list = field(default_factory=list)

    # Final response
    final_response: str = ""
    sources: list = field(default_factory=list)
    reasoning: str = ""

    # Message history between agents
    agent_messages: list = field(default_factory=list)

    # Metadata
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    processing_time_ms: float = 0.0

    def add_message(self, message: AgentMessage) -> None:
        """Add a message to the context."""
        self.agent_messages.append({
            "sender": message.sender.value,
            "receiver": message.receiver.value,
            "type": message.message_type.value,
            "content": message.content,
            "data": message.data,
            "timestamp": message.timestamp
        })

    def get_messages_for_agent(self, agent: AgentRole) -> list[dict]:
        """Get all messages sent to a specific agent."""
        return [
            msg for msg in self.agent_messages
            if msg["receiver"] == agent.value
        ]

    def to_dict(self) -> dict:
        """Convert context to dictionary."""
        return {
            "user_id": self.user_id,
            "user_role": self.user_role,
            "original_query": self.original_query,
            "retrieved_documents": self.retrieved_documents,
            "knowledge_summary": self.knowledge_summary,
            "evidence_level": self.evidence_level,
            "confidence_score": self.confidence_score,
            "patient_profile": self.patient_profile,
            "patient_history": self.patient_history,
            "relevant_symptoms": self.relevant_symptoms,
            "patient_memory_summary": self.patient_memory_summary,
            "personalized_insights": self.personalized_insights,
            "recommendations": self.recommendations,
            "follow_up_questions": self.follow_up_questions,
            "final_response": self.final_response,
            "sources": self.sources,
            "reasoning": self.reasoning,
            "agent_messages": self.agent_messages,
            "created_at": self.created_at,
            "processing_time_ms": self.processing_time_ms
        }

    def to_json(self) -> str:
        """Convert context to JSON string."""
        return json.dumps(self.to_dict(), indent=2)

    @classmethod
    def from_dict(cls, data: dict) -> "MCPContext":
        """Create context from dictionary."""
        ctx = cls(
            user_id=data.get("user_id", ""),
            user_role=data.get("user_role", "survivor"),
            original_query=data.get("original_query", "")
        )
        ctx.retrieved_documents = data.get("retrieved_documents", [])
        ctx.knowledge_summary = data.get("knowledge_summary", "")
        ctx.evidence_level = data.get("evidence_level", "")
        ctx.confidence_score = data.get("confidence_score", 0.0)
        ctx.patient_profile = data.get("patient_profile", {})
        ctx.patient_history = data.get("patient_history", [])
        ctx.relevant_symptoms = data.get("relevant_symptoms", [])
        ctx.patient_memory_summary = data.get("patient_memory_summary", "")
        ctx.personalized_insights = data.get("personalized_insights", [])
        ctx.recommendations = data.get("recommendations", [])
        ctx.follow_up_questions = data.get("follow_up_questions", [])
        ctx.final_response = data.get("final_response", "")
        ctx.sources = data.get("sources", [])
        ctx.reasoning = data.get("reasoning", "")
        ctx.agent_messages = data.get("agent_messages", [])
        return ctx


class ContextBuilder:
    """Builder pattern for constructing MCP context."""

    def __init__(self, user_id: str):
        self.context = MCPContext(user_id=user_id)

    def with_query(self, query: str) -> "ContextBuilder":
        self.context.original_query = query
        return self

    def with_user_role(self, role: str) -> "ContextBuilder":
        self.context.user_role = role
        return self

    def with_patient_profile(self, profile: dict) -> "ContextBuilder":
        self.context.patient_profile = profile
        return self

    def build(self) -> MCPContext:
        return self.context
