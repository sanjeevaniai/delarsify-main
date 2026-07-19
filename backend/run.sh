#!/bin/bash
# DeLARSify Backend Runner — unified service (app.service:app on port 8100)
#
# Serves the three shipping engines behind one FastAPI app:
#   GET  /health
#   POST /llp/predict            GET /llp/model-card
#   GET  /lars-score/questionnaire   POST /lars-score/score
#   POST /manager/recommend      POST /manager/parse   POST /manager/log-and-recommend
#
# This intentionally does NOT launch the legacy app.main (port 8000, Ollama-gated).

set -e

PORT=${PORT:-8100}

echo "================================================"
echo "  DeLARSify Backend — unified service"
echo "================================================"

# Create virtual environment if missing
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Ensure the (light) runtime deps for the unified service are present.
# app.service needs only fastapi/uvicorn/httpx/pydantic/python-dotenv — NOT the
# heavy ML stack (torch/chromadb/sentence-transformers) used by legacy app.main.
if ! python -c "import fastapi, uvicorn, httpx, dotenv" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install fastapi "uvicorn[standard]" httpx pydantic pydantic-settings python-dotenv
fi

# The LLM-backed manager endpoints (/manager/parse, /manager/log-and-recommend)
# read LLM_PROVIDER + provider key from backend/.env (loaded by app.service).
if [ ! -f ".env" ]; then
    echo "⚠  backend/.env not found — /manager/parse and /manager/log-and-recommend"
    echo "   will return 503 until you provide LLM_PROVIDER and an API key."
fi

# Free the port if a stale server is still bound
if lsof -ti:"$PORT" > /dev/null 2>&1; then
    echo "Port $PORT in use — freeing it..."
    lsof -ti:"$PORT" | xargs kill -9 2>/dev/null || true
fi

echo ""
echo "Starting server..."
echo "API:  http://localhost:$PORT"
echo "Docs: http://localhost:$PORT/docs"
echo ""

exec uvicorn app.service:app --reload --host 0.0.0.0 --port "$PORT"
