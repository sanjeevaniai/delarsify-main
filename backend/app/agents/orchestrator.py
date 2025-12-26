"""Agent Orchestrator - Coordinates the 3-agent system.

This orchestrator manages the flow between:
1. Medical Knowledge Agent (RAG)
2. Patient Context Agent (Memory)
3. Recommendation Agent (Response Generation)

It ensures proper sequencing, error handling, and audit logging.
"""
import time
from typing import Optional
from datetime import datetime

from .mcp_context import MCPContext, ContextBuilder
from .medical_knowledge_agent import MedicalKnowledgeAgent
from .patient_context_agent import PatientContextAgent
from .recommendation_agent import RecommendationAgent
from ..services.vector_store import VectorStore
from ..services.embedding_service import EmbeddingService
from ..services.ollama_service import OllamaService
from ..services.memory_service import MemoryService


class AgentOrchestrator:
    """Orchestrates the multi-agent system for RAG responses."""

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_service: EmbeddingService,
        ollama_service: OllamaService,
        memory_service: MemoryService,
        audit_logger=None,
        supabase_client=None
    ):
        """Initialize the orchestrator with all required services.

        Args:
            vector_store: ChromaDB vector store
            embedding_service: Sentence-transformers embedding service
            ollama_service: Ollama LLM service
            memory_service: Patient memory service
            audit_logger: Optional audit logger for compliance
            supabase_client: Optional Supabase client
        """
        self.audit_logger = audit_logger

        # Initialize agents
        self.medical_agent = MedicalKnowledgeAgent(
            vector_store=vector_store,
            embedding_service=embedding_service,
            ollama_service=ollama_service
        )

        self.patient_agent = PatientContextAgent(
            memory_service=memory_service,
            ollama_service=ollama_service,
            supabase_client=supabase_client
        )

        self.recommendation_agent = RecommendationAgent(
            ollama_service=ollama_service
        )

        self.memory_service = memory_service

    async def process_query(
        self,
        user_id: str,
        query: str,
        user_role: str = "survivor",
        user_profile: Optional[dict] = None,
        session_id: Optional[str] = None
    ) -> dict:
        """Process a user query through the agent pipeline.

        Args:
            user_id: Unique user identifier
            query: User's question
            user_role: User's role (survivor, caregiver, clinician, researcher)
            user_profile: Optional user profile data
            session_id: Optional session ID for audit

        Returns:
            Response dictionary with answer, sources, and metadata
        """
        start_time = time.time()

        # Log request (audit)
        if self.audit_logger:
            await self.audit_logger.log_request(
                user_id=user_id,
                action="rag_query",
                query=query,
                session_id=session_id
            )

        # Build initial context
        context = (
            ContextBuilder(user_id)
            .with_query(query)
            .with_user_role(user_role)
            .with_patient_profile(user_profile or {})
            .build()
        )

        try:
            # Step 1: Medical Knowledge Agent - Retrieve relevant research
            self._log("Step 1: Retrieving medical knowledge...")
            context = await self.medical_agent.process(context)

            # Step 2: Patient Context Agent - Load patient context
            self._log("Step 2: Loading patient context...")
            context = await self.patient_agent.process(context)

            # Step 3: Recommendation Agent - Generate personalized response
            self._log("Step 3: Generating personalized response...")
            context = await self.recommendation_agent.process(context)

            # Update memory with this interaction
            await self.patient_agent.update_memory_after_response(
                user_id=user_id,
                user_message=query,
                assistant_response=context.final_response,
                sources=context.sources
            )

            # Calculate processing time
            context.processing_time_ms = (time.time() - start_time) * 1000

            # Build response
            response = self._build_response(context)

            # Log successful response (audit)
            if self.audit_logger:
                await self.audit_logger.log_response(
                    user_id=user_id,
                    action="rag_response",
                    success=True,
                    confidence=context.confidence_score,
                    sources_count=len(context.sources),
                    session_id=session_id
                )

            return response

        except Exception as e:
            self._log(f"Error in pipeline: {e}")

            # Log error (audit)
            if self.audit_logger:
                await self.audit_logger.log_error(
                    user_id=user_id,
                    action="rag_error",
                    error=str(e),
                    session_id=session_id
                )

            # Return error response
            return {
                "response": "I apologize, but I encountered an error processing your request. Please try again.",
                "sources": [],
                "confidence": 0.0,
                "reasoning": f"Error: {str(e)}",
                "follow_up_questions": [],
                "processing_time_ms": (time.time() - start_time) * 1000,
                "error": True
            }

    def _build_response(self, context: MCPContext) -> dict:
        """Build the final response dictionary."""
        return {
            "response": context.final_response,
            "sources": [
                {
                    "title": s.get("title", "Research Paper"),
                    "url": s.get("url"),
                    "confidence": s.get("confidence", 0.0),
                    "excerpt": s.get("excerpt", "")
                }
                for s in context.sources
            ],
            "confidence": context.confidence_score,
            "reasoning": context.reasoning,
            "follow_up_questions": context.follow_up_questions,
            "recommendations": context.recommendations,
            "personalized_insights": context.personalized_insights,
            "evidence_level": context.evidence_level,
            "processing_time_ms": context.processing_time_ms,
            "agent_messages": context.agent_messages,  # For debugging/audit
            "error": False
        }

    def _log(self, message: str) -> None:
        """Log orchestrator message."""
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        print(f"[Orchestrator {timestamp}] {message}")

    async def search_knowledge(
        self,
        query: str,
        filters: Optional[dict] = None,
        limit: int = 10
    ) -> list[dict]:
        """Search the knowledge base without full agent processing.

        Args:
            query: Search query
            filters: Optional filters (type, tags, etc.)
            limit: Maximum results

        Returns:
            List of matching documents
        """
        # Use medical agent's embedding service
        query_embedding = self.medical_agent.embedding_service.embed_query(query)

        results = self.medical_agent.vector_store.search(
            query_embedding=query_embedding,
            n_results=limit,
            where=filters
        )

        documents = []
        if results and results.get("documents") and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                metadata = results["metadatas"][0][i] if results.get("metadatas") else {}
                distance = results["distances"][0][i] if results.get("distances") else 0

                documents.append({
                    "content": doc,
                    "metadata": metadata,
                    "relevance_score": 1 - distance,
                    "source": metadata.get("source", "Unknown")
                })

        return documents

    async def get_recommendations(
        self,
        user_id: str,
        user_profile: dict
    ) -> list[str]:
        """Get personalized recommendations based on user profile.

        Args:
            user_id: User identifier
            user_profile: User profile data

        Returns:
            List of recommendation strings
        """
        # Build context with profile
        context = MCPContext(user_id=user_id)
        context.patient_profile = user_profile
        context.original_query = "Generate personalized LARS management recommendations"

        # Process through patient and recommendation agents
        context = await self.patient_agent.process(context)
        context = await self.recommendation_agent.process(context)

        return context.recommendations

    async def health_check(self) -> dict:
        """Check health of all services.

        Returns:
            Health status dictionary
        """
        health = {
            "status": "healthy",
            "services": {},
            "timestamp": datetime.now().isoformat()
        }

        # Check vector store
        try:
            stats = self.medical_agent.vector_store.get_stats()
            health["services"]["vector_store"] = {
                "status": "healthy",
                "document_count": stats["document_count"]
            }
        except Exception as e:
            health["services"]["vector_store"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health["status"] = "degraded"

        # Check Ollama
        try:
            ollama_ok = await self.recommendation_agent.ollama_service.health_check()
            health["services"]["ollama"] = {
                "status": "healthy" if ollama_ok else "unhealthy"
            }
            if not ollama_ok:
                health["status"] = "degraded"
        except Exception as e:
            health["services"]["ollama"] = {
                "status": "unhealthy",
                "error": str(e)
            }
            health["status"] = "degraded"

        return health
