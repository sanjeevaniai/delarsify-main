"""API request and response models."""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# === Chat Endpoint Models ===

class ChatRequest(BaseModel):
    """Request model for /rag/chat endpoint."""
    message: str = Field(..., description="User's message/question")
    user_id: str = Field(..., description="Unique user identifier")
    context: Optional[dict] = Field(default=None, description="Additional context")
    user_role: str = Field(
        default="survivor",
        description="User role: survivor, caregiver, clinician, researcher"
    )
    session_id: Optional[str] = Field(default=None, description="Session identifier for audit")

    class Config:
        json_schema_extra = {
            "example": {
                "message": "What dietary changes help with LARS symptoms?",
                "user_id": "user_123",
                "user_role": "survivor",
                "session_id": "session_abc"
            }
        }


class Source(BaseModel):
    """Source citation model."""
    title: str
    url: Optional[str] = None
    confidence: float
    excerpt: str


class ChatResponse(BaseModel):
    """Response model for /rag/chat endpoint."""
    response: str = Field(..., description="AI-generated response")
    sources: list[Source] = Field(default=[], description="Source citations")
    confidence: float = Field(..., description="Overall confidence score 0-1")
    reasoning: str = Field(default="", description="Explanation of how response was generated")
    follow_up_questions: list[str] = Field(default=[], description="Suggested follow-up questions")
    recommendations: list[str] = Field(default=[], description="Actionable recommendations")
    evidence_level: str = Field(default="", description="Evidence level: High, Medium, Low")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")
    error: bool = Field(default=False, description="Whether an error occurred")

    class Config:
        json_schema_extra = {
            "example": {
                "response": "Based on current research, dietary modifications...",
                "sources": [
                    {
                        "title": "LARS Management Guidelines",
                        "confidence": 0.92,
                        "excerpt": "Low FODMAP diet shows..."
                    }
                ],
                "confidence": 0.88,
                "reasoning": "Based on 3 research papers with high evidence level",
                "follow_up_questions": ["Would you like specific meal suggestions?"],
                "recommendations": ["Start with low FODMAP diet", "Keep a food diary"],
                "evidence_level": "High",
                "processing_time_ms": 1250.5,
                "error": False
            }
        }


# === Search Endpoint Models ===

class SearchRequest(BaseModel):
    """Request model for /rag/search endpoint."""
    query: str = Field(..., description="Search query")
    filters: Optional[dict] = Field(default=None, description="Optional filters")
    limit: int = Field(default=10, ge=1, le=50, description="Maximum results")

    class Config:
        json_schema_extra = {
            "example": {
                "query": "microbiome and LARS",
                "limit": 5
            }
        }


class SearchResult(BaseModel):
    """Single search result."""
    content: str
    source: str
    paper_id: Optional[str] = None
    relevance_score: float
    metadata: Optional[dict] = None


class SearchResponse(BaseModel):
    """Response model for /rag/search endpoint."""
    results: list[SearchResult]
    total: int
    query: str

    class Config:
        json_schema_extra = {
            "example": {
                "results": [
                    {
                        "content": "The gut microbiome plays a crucial role...",
                        "source": "Microbiome Analysis in LARS Patients",
                        "paper_id": "paper_LARS_2",
                        "relevance_score": 0.95
                    }
                ],
                "total": 1,
                "query": "microbiome and LARS"
            }
        }


# === Recommendations Endpoint Models ===

class RecommendationsRequest(BaseModel):
    """Request model for /rag/recommendations endpoint."""
    user_id: str = Field(..., description="User identifier")
    profile: Optional[dict] = Field(default=None, description="User profile data")

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "user_123",
                "profile": {
                    "current_lars_score": 32,
                    "primary_symptoms": ["urgency", "clustering"],
                    "surgery_type": "LAR"
                }
            }
        }


class RecommendationsResponse(BaseModel):
    """Response model for /rag/recommendations endpoint."""
    recommendations: list[str]
    personalized: bool
    based_on: list[str]  # What data was used

    class Config:
        json_schema_extra = {
            "example": {
                "recommendations": [
                    "Consider pelvic floor exercises to reduce urgency",
                    "Try spacing meals throughout the day"
                ],
                "personalized": True,
                "based_on": ["lars_score", "symptoms", "surgery_type"]
            }
        }


# === Paper Ingestion Models ===

class PaperUploadResponse(BaseModel):
    """Response for paper upload/ingestion."""
    paper_id: str
    filename: str
    title: str
    chunks_created: int
    status: str
    message: str


class PipelineStatsResponse(BaseModel):
    """Response for pipeline statistics."""
    papers_processed: int
    papers_failed: int
    total_chunks: int
    vector_store_count: int


# === Health Check Models ===

class ServiceHealth(BaseModel):
    """Health status of a service."""
    status: str
    details: Optional[dict] = None


class HealthResponse(BaseModel):
    """Response for health check endpoint."""
    status: str
    timestamp: str
    services: dict[str, ServiceHealth]
