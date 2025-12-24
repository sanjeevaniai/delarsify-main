"""Streaming support for real-time responses."""
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator
import json

from .models import ChatRequest


streaming_router = APIRouter()


async def stream_chat_response(
    request: ChatRequest,
    orchestrator
) -> AsyncGenerator[str, None]:
    """Stream chat response for zero-latency feel.

    Yields Server-Sent Events (SSE) format.
    """
    # First, quickly acknowledge receipt
    yield f"data: {json.dumps({'type': 'status', 'content': 'Processing your question...'})}\n\n"

    # Get context quickly (parallel)
    import asyncio

    # Start embedding and context loading in parallel
    yield f"data: {json.dumps({'type': 'status', 'content': 'Searching research papers...'})}\n\n"

    # Get the orchestrator's components
    medical_agent = orchestrator.medical_agent
    patient_agent = orchestrator.patient_agent
    ollama = orchestrator.recommendation_agent.ollama_service

    # Build context
    from ..agents.mcp_context import MCPContext, ContextBuilder
    context = (
        ContextBuilder(request.user_id)
        .with_query(request.message)
        .with_user_role(request.user_role)
        .build()
    )

    # Process medical and patient context
    context = await medical_agent.process(context)
    yield f"data: {json.dumps({'type': 'status', 'content': f'Found {len(context.retrieved_documents)} relevant sources'})}\n\n"

    context = await patient_agent.process(context)

    # Build prompt for streaming
    system_prompt = orchestrator.recommendation_agent.SYSTEM_PROMPTS.get(
        request.user_role,
        orchestrator.recommendation_agent.SYSTEM_PROMPTS["survivor"]
    )

    prompt = orchestrator.recommendation_agent._build_response_prompt(context)

    # Stream the LLM response
    yield f"data: {json.dumps({'type': 'start', 'content': ''})}\n\n"

    full_response = ""
    async for chunk in ollama.generate_stream(prompt, system_prompt):
        full_response += chunk
        yield f"data: {json.dumps({'type': 'chunk', 'content': chunk})}\n\n"

    # Send sources at the end
    sources = [
        {
            "title": s.get("title", "Research"),
            "confidence": s.get("confidence", 0),
            "excerpt": s.get("excerpt", "")[:100]
        }
        for s in context.sources[:3]
    ]

    yield f"data: {json.dumps({'type': 'sources', 'content': sources})}\n\n"
    yield f"data: {json.dumps({'type': 'done', 'content': ''})}\n\n"


@streaming_router.post("/rag/chat/stream", tags=["RAG"])
async def chat_stream(request: ChatRequest, req: Request):
    """
    Streaming chat endpoint for real-time responses.

    Returns Server-Sent Events (SSE) stream.
    Use this for zero-latency feel in UI.

    Event types:
    - status: Progress updates ("Searching...")
    - start: Response beginning
    - chunk: Text chunk (stream these to UI)
    - sources: Source citations
    - done: Stream complete
    """
    orchestrator = req.app.state.orchestrator

    return StreamingResponse(
        stream_chat_response(request, orchestrator),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )
