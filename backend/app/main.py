"""DeLARSify RAG Backend - Main Application.

This is the entry point for the FastAPI application.
It initializes all services and sets up the API routes.
"""
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .api.routes import router
from .api.streaming import streaming_router
from .api.governance import governance_router
from .services.cache_service import CacheService
from .services.vector_store import VectorStore
from .services.embedding_service import EmbeddingService
from .services.ollama_service import OllamaService
from .services.memory_service import MemoryService
from .services.paper_ingestion import PaperIngestionPipeline
from .agents.orchestrator import AgentOrchestrator
from .security.audit_logger import AuditLogger
from .security.privacy_guard import PrivacyGuard
from .security.hipaa_compliance import HIPAACompliance
from .security.gdpr_compliance import GDPRComplianceService
from .governance.governance_score import GovernanceScorer
from .governance.fairness import FairnessMonitor
from .governance.model_card import ModelCardGenerator
from .governance.compliance_manifest import ComplianceManifestService
from .compliance.india_dpdp import IndiaDPDPCompliance
from .compliance.eu_ai_act import EUAIActCompliance
from .compliance.regional import RegionalComplianceService
from .api.compliance import compliance_router
from .api.scoring import router as scoring_router
from .api.lars import router as lars_router


settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager - handles startup and shutdown."""

    print("=" * 50)
    print("DeLARSify RAG Backend Starting...")
    print("=" * 50)

    # Initialize services
    print("\n[1/7] Initializing embedding service...")
    embedding_service = EmbeddingService(model_name=settings.embedding_model)

    print("\n[2/7] Initializing vector store...")
    vector_store = VectorStore(
        persist_directory=settings.chroma_persist_directory,
        collection_name=settings.chroma_collection_name
    )

    print("\n[3/7] Initializing Ollama service...")
    ollama_service = OllamaService(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model
    )

    print("\n[4/7] Initializing memory service...")
    memory_service = MemoryService()

    print("\n[5/7] Initializing security services...")
    audit_logger = AuditLogger()
    privacy_guard = PrivacyGuard()
    hipaa_compliance = HIPAACompliance(audit_logger=audit_logger)

    print("\n[6/7] Initializing agent orchestrator...")
    orchestrator = AgentOrchestrator(
        vector_store=vector_store,
        embedding_service=embedding_service,
        ollama_service=ollama_service,
        memory_service=memory_service,
        audit_logger=audit_logger
    )

    print("\n[7/11] Initializing cache service...")
    cache_service = CacheService()

    print("\n[8/11] Initializing governance services...")
    governance_scorer = GovernanceScorer(system_name="DeLARSify", version="1.0.0")
    fairness_monitor = FairnessMonitor()
    model_card_generator = ModelCardGenerator()
    manifest_service = ComplianceManifestService()

    # Generate model cards
    model_cards = {
        "llm": model_card_generator.create_llm_card(settings.ollama_model),
        "embedding": model_card_generator.create_embedding_card(settings.embedding_model),
    }

    print("\n[9/14] Initializing GDPR compliance service...")
    gdpr_service = GDPRComplianceService()

    print("\n[10/14] Initializing India DPDP compliance...")
    india_compliance = IndiaDPDPCompliance()

    print("\n[11/14] Initializing EU AI Act compliance...")
    eu_compliance = EUAIActCompliance()

    print("\n[12/14] Initializing regional compliance service...")
    regional_compliance = RegionalComplianceService()
    regional_compliance.set_india_service(india_compliance)
    regional_compliance.set_eu_service(eu_compliance)

    print("\n[13/14] Running initial governance checks...")
    initial_checks = governance_scorer.run_automated_checks()
    initial_report = governance_scorer.generate_report(initial_checks)
    print(f"  - Governance Score: {initial_report.overall_score}/100 (Grade: {initial_report.grade})")

    print("\n[14/14] Initializing paper ingestion pipeline...")
    pipeline = PaperIngestionPipeline(
        papers_directory=settings.papers_directory,
        embedding_service=embedding_service,
        vector_store=vector_store
    )

    # Check if papers need to be ingested
    stats = pipeline.get_stats()
    if stats["vector_store_count"] == 0:
        print("\n[AUTO] No papers in vector store. Running initial ingestion...")
        pipeline.ingest_all()

    # Store services in app state
    app.state.embedding_service = embedding_service
    app.state.vector_store = vector_store
    app.state.ollama_service = ollama_service
    app.state.memory_service = memory_service
    app.state.orchestrator = orchestrator
    app.state.pipeline = pipeline
    app.state.audit_logger = audit_logger
    app.state.privacy_guard = privacy_guard
    app.state.hipaa_compliance = hipaa_compliance
    app.state.cache_service = cache_service

    # Governance services
    app.state.governance_scorer = governance_scorer
    app.state.fairness_monitor = fairness_monitor
    app.state.model_cards = model_cards
    app.state.manifest_service = manifest_service
    app.state.gdpr_service = gdpr_service

    # Regional compliance services
    app.state.india_compliance = india_compliance
    app.state.eu_compliance = eu_compliance
    app.state.regional_compliance = regional_compliance

    print("\n" + "=" * 50)
    print("DeLARSify RAG Backend Ready!")
    print(f"  - Papers processed: {stats['papers_processed']}")
    print(f"  - Total chunks: {stats['vector_store_count']}")
    print(f"  - Ollama model: {settings.ollama_model}")
    print(f"  - Embedding model: {settings.embedding_model}")
    print(f"  - Governance Score: {initial_report.overall_score}/100 ({initial_report.grade})")
    print("  - METRIS Integration: /api/governance/metris-summary")
    print("  - Regional Compliance: /api/compliance/global")
    print("  - LARS Recovery Score: /api/score/explain")
    print("  - LARS Agent: /api/lars/chat/{patient_id}")
    print("=" * 50 + "\n")

    yield  # Application runs here

    # Shutdown
    print("\nShutting down DeLARSify RAG Backend...")
    await ollama_service.close()
    print("Shutdown complete.")


# Create FastAPI application
app = FastAPI(
    title="DeLARSify RAG Backend",
    description="""
    ## Agentic RAG System for LARS Management

    This API provides AI-powered support for Low Anterior Resection Syndrome (LARS)
    management through a multi-agent system.

    ### Features

    - **Chat (SIA)**: Evidence-based conversational AI assistant
    - **Search**: Semantic search over LARS research papers
    - **Recommendations**: Personalized health recommendations
    - **Paper Management**: Continuous ingestion of new research

    ### Architecture

    The system uses 3 specialized agents:
    1. **Medical Knowledge Agent**: RAG over research papers
    2. **Patient Context Agent**: Patient history and memory
    3. **Recommendation Agent**: Personalized response generation

    ### Compliance

    - HIPAA-compliant audit logging
    - Privacy-preserving data handling
    - Role-based access control

    ### For Investors & Partners

    This backend is designed to support clinical partnerships and
    scale with growing research corpus.
    """,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router)
app.include_router(streaming_router)  # Streaming endpoints for zero-latency
app.include_router(governance_router, prefix="/api")  # Governance/METRIS endpoints
app.include_router(compliance_router, prefix="/api")  # Regional compliance endpoints
app.include_router(scoring_router)  # LARS Recovery Score endpoints
app.include_router(lars_router)  # LARS conversational agent


# For running with uvicorn directly
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
