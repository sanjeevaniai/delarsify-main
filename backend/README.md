# DeLARSify RAG Backend

Agentic RAG (Retrieval-Augmented Generation) backend for LARS management platform.

## Architecture

### 3-Agent System with MCP Context Sharing

```
┌─────────────────────────────────────────────────────────────┐
│                    Agent Orchestrator                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────┐  MCP   ┌──────────────────┐           │
│  │ Medical Knowledge│◄─────►│  Patient Context  │           │
│  │     Agent        │       │      Agent        │           │
│  │                  │       │                   │           │
│  │ • RAG over papers│       │ • Profile loading │           │
│  │ • Evidence levels│       │ • Memory (MD files)│          │
│  │ • Source citation│       │ • Symptom tracking│           │
│  └────────┬─────────┘       └────────┬──────────┘           │
│           │                          │                       │
│           └──────────┬───────────────┘                       │
│                      ▼                                       │
│           ┌──────────────────┐                               │
│           │  Recommendation  │                               │
│           │      Agent       │                               │
│           │                  │                               │
│           │ • Role-based     │                               │
│           │ • Personalized   │                               │
│           │ • Evidence-based │                               │
│           └──────────────────┘                               │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| API Framework | FastAPI | REST API endpoints |
| LLM | Ollama (local) | Text generation |
| Embeddings | sentence-transformers | Document embeddings |
| Vector DB | ChromaDB | Semantic search |
| PDF Processing | PyMuPDF | Extract text from papers |
| Memory | Markdown files | Patient context persistence |

### Key Features

- **100% Open Source**: No paid APIs or services required
- **HIPAA Compliant**: Audit logging, PHI protection, access controls
- **Scalable**: Continuous paper ingestion pipeline
- **Role-Based**: Different responses for survivors, caregivers, clinicians, researchers

## Quick Start

### Prerequisites

1. **Python 3.11+**
2. **Ollama** installed and running locally
   ```bash
   # Install Ollama (macOS/Linux)
   curl -fsSL https://ollama.com/install.sh | sh

   # Pull a model
   ollama pull llama3.2
   ```

### Installation

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
```

### Running the Server

```bash
# Start the server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or run directly
python -m app.main
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Chat (SIA Assistant)
```bash
POST /rag/chat
{
  "message": "What helps with LARS symptoms?",
  "user_id": "user_123",
  "user_role": "survivor"
}
```

### Search Knowledge Base
```bash
POST /rag/search
{
  "query": "microbiome LARS",
  "limit": 5
}
```

### Get Recommendations
```bash
POST /rag/recommendations
{
  "user_id": "user_123",
  "profile": {
    "current_lars_score": 32,
    "primary_symptoms": ["urgency", "clustering"]
  }
}
```

### Paper Management
```bash
# Ingest all papers
POST /papers/ingest-all

# Upload new paper
POST /papers/ingest (multipart/form-data)

# Get stats
GET /papers/stats
```

### Health Check
```bash
GET /health
```

## Project Structure

```
backend/
├── app/
│   ├── agents/              # 3-agent system
│   │   ├── base_agent.py
│   │   ├── medical_knowledge_agent.py
│   │   ├── patient_context_agent.py
│   │   ├── recommendation_agent.py
│   │   ├── orchestrator.py
│   │   └── mcp_context.py   # MCP protocol
│   │
│   ├── api/                 # FastAPI routes
│   │   ├── routes.py
│   │   └── models.py
│   │
│   ├── security/            # HIPAA compliance
│   │   ├── audit_logger.py
│   │   ├── privacy_guard.py
│   │   └── hipaa_compliance.py
│   │
│   ├── services/            # Core services
│   │   ├── pdf_processor.py
│   │   ├── embedding_service.py
│   │   ├── vector_store.py
│   │   ├── ollama_service.py
│   │   ├── memory_service.py
│   │   └── paper_ingestion.py
│   │
│   ├── config.py
│   └── main.py
│
├── data/                    # Runtime data
│   ├── chroma/             # Vector store
│   ├── memories/           # Patient memory files
│   └── audit_logs/         # HIPAA audit logs
│
├── requirements.txt
├── .env.example
└── README.md
```

## Compliance & Security

### HIPAA Technical Safeguards

- **Access Controls**: Role-based access matrix
- **Audit Controls**: All PHI access logged with integrity hashes
- **Integrity Controls**: SHA-256 hashes for tamper detection
- **Privacy**: PII detection, data minimization, anonymization

### Audit Log Format

```json
{
  "event_id": "uuid",
  "timestamp": "2024-01-15T10:30:00Z",
  "event_type": "phi_access",
  "user_id_hash": "a1b2c3...",
  "action": "rag_query",
  "details": {...},
  "integrity_hash": "sha256..."
}
```

## For Investors

This backend is designed for:

1. **Clinical Partnerships**: HIPAA-ready, audit trails
2. **Scalability**: Continuous paper ingestion
3. **Demo-Ready**: Full API documentation
4. **Open Source**: No licensing fees

### Metrics Available

- Papers processed
- Query response times
- Confidence scores
- Evidence levels

## Development

### Running Tests

```bash
pytest tests/
```

### Adding New Papers

Drop PDF files into `papers_RAG/` directory, then:

```bash
# Via API
curl -X POST http://localhost:8000/papers/ingest-all

# Or restart server (auto-ingests on startup)
```

### Changing LLM Model

Update `.env`:
```
OLLAMA_MODEL=mistral  # or mixtral, llama3.1:70b, etc.
```

## License

MIT License - See LICENSE file
