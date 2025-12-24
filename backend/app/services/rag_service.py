"""RAG Service - Main service class combining all RAG functionality.

This provides a simpler interface for using the RAG system
without directly managing the orchestrator.
"""
from typing import Optional
from ..agents.orchestrator import AgentOrchestrator
from .vector_store import VectorStore
from .embedding_service import EmbeddingService
from .ollama_service import OllamaService
from .memory_service import MemoryService
from .paper_ingestion import PaperIngestionPipeline
from ..security.audit_logger import AuditLogger


class RAGService:
    """High-level RAG service combining all components."""

    def __init__(
        self,
        papers_directory: str = "../papers_RAG",
        ollama_model: str = "llama3.2",
        embedding_model: str = "all-MiniLM-L6-v2",
        chroma_directory: str = "./data/chroma"
    ):
        """Initialize the RAG service with all components.

        Args:
            papers_directory: Path to research papers
            ollama_model: Ollama model name
            embedding_model: Sentence-transformer model name
            chroma_directory: ChromaDB persistence directory
        """
        # Initialize core services
        self.embedding_service = EmbeddingService(model_name=embedding_model)
        self.vector_store = VectorStore(persist_directory=chroma_directory)
        self.ollama_service = OllamaService(model=ollama_model)
        self.memory_service = MemoryService()
        self.audit_logger = AuditLogger()

        # Initialize orchestrator
        self.orchestrator = AgentOrchestrator(
            vector_store=self.vector_store,
            embedding_service=self.embedding_service,
            ollama_service=self.ollama_service,
            memory_service=self.memory_service,
            audit_logger=self.audit_logger
        )

        # Initialize paper pipeline
        self.pipeline = PaperIngestionPipeline(
            papers_directory=papers_directory,
            embedding_service=self.embedding_service,
            vector_store=self.vector_store
        )

    async def chat(
        self,
        message: str,
        user_id: str,
        user_role: str = "survivor",
        user_profile: Optional[dict] = None
    ) -> dict:
        """Send a chat message and get a response.

        Args:
            message: User's question
            user_id: User identifier
            user_role: User's role
            user_profile: Optional user profile

        Returns:
            Response dictionary
        """
        return await self.orchestrator.process_query(
            user_id=user_id,
            query=message,
            user_role=user_role,
            user_profile=user_profile
        )

    async def search(self, query: str, limit: int = 5) -> list[dict]:
        """Search the knowledge base.

        Args:
            query: Search query
            limit: Maximum results

        Returns:
            List of matching documents
        """
        return await self.orchestrator.search_knowledge(query=query, limit=limit)

    async def get_recommendations(
        self,
        user_id: str,
        profile: dict
    ) -> list[str]:
        """Get personalized recommendations.

        Args:
            user_id: User identifier
            profile: User profile

        Returns:
            List of recommendations
        """
        return await self.orchestrator.get_recommendations(
            user_id=user_id,
            user_profile=profile
        )

    def ingest_papers(self, force: bool = False) -> dict:
        """Ingest all papers from directory.

        Args:
            force: Force re-ingestion

        Returns:
            Ingestion results
        """
        return self.pipeline.ingest_all(force=force)

    def get_stats(self) -> dict:
        """Get system statistics.

        Returns:
            Statistics dictionary
        """
        pipeline_stats = self.pipeline.get_stats()
        return {
            "papers": pipeline_stats,
            "vector_store": self.vector_store.get_stats(),
            "patients_with_memory": len(self.memory_service.list_patients())
        }

    async def health_check(self) -> dict:
        """Check system health.

        Returns:
            Health status
        """
        return await self.orchestrator.health_check()

    async def close(self):
        """Clean up resources."""
        await self.ollama_service.close()
