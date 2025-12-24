#!/bin/bash
# DeLARSify Backend Runner

set -e

echo "================================================"
echo "  DeLARSify RAG Backend"
echo "================================================"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r requirements.txt
fi

# Check if Ollama is running
echo "Checking Ollama status..."
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "✓ Ollama is running"
else
    echo "✗ Ollama is not running. Please start Ollama first:"
    echo "  ollama serve"
    exit 1
fi

# Check if model is available
MODEL=${OLLAMA_MODEL:-llama3.2}
if curl -s http://localhost:11434/api/tags | grep -q "$MODEL"; then
    echo "✓ Model $MODEL is available"
else
    echo "✗ Model $MODEL not found. Pulling..."
    ollama pull $MODEL
fi

# Create data directories
mkdir -p data/chroma data/memories data/audit_logs

# Start the server
echo ""
echo "Starting server..."
echo "API: http://localhost:8000"
echo "Docs: http://localhost:8000/docs"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
