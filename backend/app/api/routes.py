"""API Routes for DeLARSify RAG Backend."""
from fastapi import APIRouter, HTTPException, Depends, Request, UploadFile, File
from fastapi.responses import JSONResponse
from typing import Optional
import time
from datetime import datetime

from .models import (
    ChatRequest, ChatResponse,
    SearchRequest, SearchResponse, SearchResult,
    RecommendationsRequest, RecommendationsResponse,
    PaperUploadResponse, PipelineStatsResponse,
    HealthResponse, ServiceHealth
)


router = APIRouter()


# Dependency to get orchestrator from app state
def get_orchestrator(request: Request):
    """Get the agent orchestrator from app state."""
    return request.app.state.orchestrator


def get_pipeline(request: Request):
    """Get the paper ingestion pipeline from app state."""
    return request.app.state.pipeline


def get_audit_logger(request: Request):
    """Get the audit logger from app state."""
    return request.app.state.audit_logger


def get_privacy_guard(request: Request):
    """Get the privacy guard from app state."""
    return request.app.state.privacy_guard


# === RAG Endpoints ===

@router.post("/rag/chat", response_model=ChatResponse, tags=["RAG"])
async def chat(
    request: ChatRequest,
    orchestrator=Depends(get_orchestrator),
    audit_logger=Depends(get_audit_logger),
    privacy_guard=Depends(get_privacy_guard)
):
    """
    Main chat endpoint for SIA (Sweet Intelligent Assistant).

    This endpoint:
    1. Retrieves relevant medical knowledge from research papers
    2. Considers patient context and history
    3. Generates a personalized, evidence-based response

    The response includes source citations, confidence scores,
    and follow-up questions.
    """
    # Sanitize input for logging
    sanitized = privacy_guard.sanitize_for_logging({
        "message": request.message,
        "user_id": request.user_id
    })

    try:
        # Process through agent orchestrator
        result = await orchestrator.process_query(
            user_id=request.user_id,
            query=request.message,
            user_role=request.user_role,
            user_profile=request.context.get("user_profile") if request.context else None,
            session_id=request.session_id
        )

        return ChatResponse(
            response=result["response"],
            sources=[
                {
                    "title": s.get("title", ""),
                    "url": s.get("url"),
                    "confidence": s.get("confidence", 0),
                    "excerpt": s.get("excerpt", "")
                }
                for s in result.get("sources", [])
            ],
            confidence=result.get("confidence", 0),
            reasoning=result.get("reasoning", ""),
            follow_up_questions=result.get("follow_up_questions", []),
            recommendations=result.get("recommendations", []),
            evidence_level=result.get("evidence_level", ""),
            processing_time_ms=result.get("processing_time_ms", 0),
            error=result.get("error", False)
        )

    except Exception as e:
        # Log error
        if audit_logger:
            await audit_logger.log_error(
                user_id=request.user_id,
                action="chat_error",
                error=str(e),
                session_id=request.session_id
            )

        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat request: {str(e)}"
        )


@router.post("/rag/search", response_model=SearchResponse, tags=["RAG"])
async def search(
    request: SearchRequest,
    orchestrator=Depends(get_orchestrator)
):
    """
    Search the knowledge base for relevant documents.

    Returns matching document chunks with relevance scores.
    Useful for exploring the research corpus without full chat processing.
    """
    try:
        results = await orchestrator.search_knowledge(
            query=request.query,
            filters=request.filters,
            limit=request.limit
        )

        return SearchResponse(
            results=[
                SearchResult(
                    content=r["content"],
                    source=r["source"],
                    paper_id=r.get("metadata", {}).get("paper_id"),
                    relevance_score=r["relevance_score"],
                    metadata=r.get("metadata")
                )
                for r in results
            ],
            total=len(results),
            query=request.query
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error searching knowledge base: {str(e)}"
        )


@router.post("/rag/recommendations", response_model=RecommendationsResponse, tags=["RAG"])
async def get_recommendations(
    request: RecommendationsRequest,
    orchestrator=Depends(get_orchestrator),
    privacy_guard=Depends(get_privacy_guard)
):
    """
    Get personalized recommendations based on user profile.

    Analyzes the user's medical profile and generates
    evidence-based recommendations for LARS management.
    """
    try:
        # Apply data minimization
        if request.profile:
            minimized_profile = privacy_guard.minimize_data(
                request.profile,
                purpose="chat"
            )
        else:
            minimized_profile = {}

        recommendations = await orchestrator.get_recommendations(
            user_id=request.user_id,
            user_profile=minimized_profile
        )

        based_on = []
        if minimized_profile.get("current_lars_score"):
            based_on.append("lars_score")
        if minimized_profile.get("primary_symptoms"):
            based_on.append("symptoms")
        if minimized_profile.get("surgery_type"):
            based_on.append("surgery_type")

        return RecommendationsResponse(
            recommendations=recommendations,
            personalized=bool(minimized_profile),
            based_on=based_on
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating recommendations: {str(e)}"
        )


# === Paper Management Endpoints ===

@router.post("/papers/ingest", response_model=PaperUploadResponse, tags=["Papers"])
async def ingest_paper(
    file: UploadFile = File(...),
    pipeline=Depends(get_pipeline)
):
    """
    Upload and ingest a new research paper.

    The paper will be:
    1. Saved to the papers directory
    2. Text extracted from PDF
    3. Chunked and embedded
    4. Added to the vector store
    """
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    try:
        # Save uploaded file
        filepath = pipeline.papers_directory / file.filename
        content = await file.read()

        with open(filepath, 'wb') as f:
            f.write(content)

        # Ingest the paper
        metadata = pipeline.ingest_paper(filepath)

        return PaperUploadResponse(
            paper_id=metadata.paper_id,
            filename=metadata.filename,
            title=metadata.title,
            chunks_created=metadata.chunk_count,
            status=metadata.status,
            message=f"Paper ingested successfully with {metadata.chunk_count} chunks"
            if metadata.status == "processed"
            else f"Ingestion failed: {metadata.error}"
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error ingesting paper: {str(e)}"
        )


@router.post("/papers/ingest-all", tags=["Papers"])
async def ingest_all_papers(
    force: bool = False,
    pipeline=Depends(get_pipeline)
):
    """
    Ingest all papers from the papers directory.

    Set force=true to re-ingest previously processed papers.
    """
    try:
        results = pipeline.ingest_all(force=force)
        return results

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error in bulk ingestion: {str(e)}"
        )


@router.get("/papers/stats", response_model=PipelineStatsResponse, tags=["Papers"])
async def get_paper_stats(pipeline=Depends(get_pipeline)):
    """
    Get statistics about ingested papers.
    """
    stats = pipeline.get_stats()
    return PipelineStatsResponse(
        papers_processed=stats["papers_processed"],
        papers_failed=stats["papers_failed"],
        total_chunks=stats["total_chunks"],
        vector_store_count=stats["vector_store_count"]
    )


@router.get("/papers", tags=["Papers"])
async def list_papers(pipeline=Depends(get_pipeline)):
    """
    List all papers in the system.
    """
    stats = pipeline.get_stats()
    return {"papers": stats["papers"]}


# === Health Endpoints ===

@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check(orchestrator=Depends(get_orchestrator)):
    """
    Check health status of all services.

    Returns status of:
    - Vector store (ChromaDB)
    - LLM service (Ollama)
    - Overall system health
    """
    health = await orchestrator.health_check()

    return HealthResponse(
        status=health["status"],
        timestamp=health["timestamp"],
        services={
            name: ServiceHealth(
                status=info["status"],
                details=info
            )
            for name, info in health["services"].items()
        }
    )


@router.get("/", tags=["System"])
async def root():
    """
    API root endpoint.
    """
    return {
        "name": "DeLARSify RAG Backend",
        "version": "1.0.0",
        "description": "Agentic RAG system for LARS management",
        "endpoints": {
            "chat": "/rag/chat",
            "search": "/rag/search",
            "recommendations": "/rag/recommendations",
            "papers": "/papers",
            "health": "/health"
        },
        "documentation": "/docs"
    }


# === Audit Endpoints (Admin only) ===

@router.get("/audit/verify", tags=["Admin"])
async def verify_audit_logs(audit_logger=Depends(get_audit_logger)):
    """
    Verify integrity of audit logs.

    Checks for any tampered records using integrity hashes.
    """
    if not audit_logger:
        return {"status": "audit_logging_disabled"}

    result = await audit_logger.verify_integrity()
    return result
