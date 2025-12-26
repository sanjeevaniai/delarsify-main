"""Base agent class for the agentic system."""
from abc import ABC, abstractmethod
from typing import Optional
from .mcp_context import MCPContext, AgentRole, AgentMessage, MessageType


class BaseAgent(ABC):
    """Abstract base class for all agents."""

    def __init__(self, role: AgentRole, name: str):
        """Initialize base agent.

        Args:
            role: The agent's role in the system
            name: Human-readable name for the agent
        """
        self.role = role
        self.name = name

    @abstractmethod
    async def process(self, context: MCPContext) -> MCPContext:
        """Process the context and update it with agent's contribution.

        Args:
            context: The shared MCP context

        Returns:
            Updated context with this agent's contributions
        """
        pass

    def send_message(
        self,
        context: MCPContext,
        receiver: AgentRole,
        message_type: MessageType,
        content: str,
        data: dict = None
    ) -> None:
        """Send a message to another agent via context.

        Args:
            context: The shared context
            receiver: Target agent role
            message_type: Type of message
            content: Message content
            data: Optional structured data
        """
        message = AgentMessage(
            sender=self.role,
            receiver=receiver,
            message_type=message_type,
            content=content,
            data=data or {}
        )
        context.add_message(message)

    def get_messages(self, context: MCPContext) -> list[dict]:
        """Get all messages sent to this agent.

        Args:
            context: The shared context

        Returns:
            List of messages for this agent
        """
        return context.get_messages_for_agent(self.role)

    def log(self, message: str) -> None:
        """Log a message from this agent."""
        print(f"[{self.name}] {message}")
