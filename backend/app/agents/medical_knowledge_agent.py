"""Medical Knowledge Agent - RAG over LARS research papers.

This agent is responsible for:
1. Retrieving relevant research from the vector store
2. Summarizing medical knowledge
3. Providing evidence levels and confidence scores
"""
from typing import Optional
from .base_agent import BaseAgent
from .mcp_context import MCPContext, AgentRole, MessageType
from ..services.vector_store import VectorStore
from ..services.embedding_service import EmbeddingService
from ..services.ollama_service import OllamaService


class MedicalKnowledgeAgent(BaseAgent):
    """Agent for retrieving and synthesizing medical knowledge."""

    SYSTEM_PROMPT = """You are a medical knowledge specialist focused on Low Anterior Resection Syndrome (LARS).

Your role is to:
1. Analyze retrieved research documents
2. Synthesize evidence-based information
3. Provide clear, accurate medical information
4. Cite sources and indicate evidence levels

Always be accurate and cite your sources. If information is uncertain, say so.
Do not provide medical advice - only factual information from research.

Format your response as:
SUMMARY: [Brief summary of relevant knowledge]
EVIDENCE_LEVEL: [High/Medium/Low based on study quality]
KEY_FINDINGS: [Bullet points of main findings]
SOURCES: [List of source papers used]
"""

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_service: EmbeddingService,
        ollama_service: OllamaService,
        n_results: int = 5
    ):
        """Initialize Medical Knowledge Agent.

        Args:
            vector_store: ChromaDB vector store
            embedding_service: Embedding service
            ollama_service: Ollama LLM service
            n_results: Number of documents to retrieve
        """
        super().__init__(AgentRole.MEDICAL_KNOWLEDGE, "Medical Knowledge Agent")
        self.vector_store = vector_store
        self.embedding_service = embedding_service
        self.ollama_service = ollama_service
        self.n_results = n_results

    async def process(self, context: MCPContext) -> MCPContext:
        """Retrieve and synthesize medical knowledge.

        Args:
            context: Shared MCP context with query

        Returns:
            Updated context with retrieved knowledge
        """
        self.log(f"Processing query: {context.original_query[:50]}...")

        # Step 1: Generate query embedding
        query_embedding = self.embedding_service.embed_query(context.original_query)

        # Step 2: Retrieve relevant documents
        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=self.n_results
        )

        # Step 3: Format retrieved documents
        retrieved_docs = []
        if results and results.get("documents") and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                metadata = results["metadatas"][0][i] if results.get("metadatas") else {}
                distance = results["distances"][0][i] if results.get("distances") else 0

                retrieved_docs.append({
                    "content": doc,
                    "metadata": metadata,
                    "relevance_score": 1 - distance,  # Convert distance to similarity
                    "source": metadata.get("source", "Unknown")
                })

        context.retrieved_documents = retrieved_docs

        # Step 4: If documents found, synthesize with LLM
        if retrieved_docs:
            synthesis_prompt = self._build_synthesis_prompt(
                context.original_query,
                retrieved_docs
            )

            try:
                synthesis = await self.ollama_service.generate(
                    prompt=synthesis_prompt,
                    system_prompt=self.SYSTEM_PROMPT,
                    temperature=0.3  # Lower temperature for factual responses
                )

                # Parse synthesis response
                parsed = self._parse_synthesis(synthesis)
                context.knowledge_summary = parsed.get("summary", synthesis)
                context.evidence_level = parsed.get("evidence_level", "Medium")
                context.confidence_score = self._calculate_confidence(retrieved_docs)

                # Build sources list
                context.sources = [
                    {
                        "title": doc["metadata"].get("source", "Research Paper"),
                        "excerpt": doc["content"][:200] + "...",
                        "confidence": doc["relevance_score"]
                    }
                    for doc in retrieved_docs[:3]
                ]

            except Exception as e:
                self.log(f"Error in synthesis: {e}")
                context.knowledge_summary = "Unable to synthesize knowledge at this time."
                context.confidence_score = 0.0

        else:
            context.knowledge_summary = "No relevant research documents found for this query."
            context.confidence_score = 0.0

        # Send message to Recommendation Agent
        self.send_message(
            context,
            AgentRole.RECOMMENDATION,
            MessageType.RESPONSE,
            f"Retrieved {len(retrieved_docs)} relevant documents",
            {"document_count": len(retrieved_docs), "confidence": context.confidence_score}
        )

        self.log(f"Retrieved {len(retrieved_docs)} documents, confidence: {context.confidence_score:.2f}")
        return context

    def _build_synthesis_prompt(self, query: str, documents: list) -> str:
        """Build prompt for knowledge synthesis."""
        docs_text = "\n\n".join([
            f"[Document {i+1}] (Source: {doc['metadata'].get('source', 'Unknown')})\n{doc['content']}"
            for i, doc in enumerate(documents)
        ])

        return f"""Based on the following research documents, answer this question about LARS:

QUESTION: {query}

RESEARCH DOCUMENTS:
{docs_text}

Provide a synthesis of the relevant information from these documents.
"""

    def _parse_synthesis(self, synthesis: str) -> dict:
        """Parse the structured synthesis response."""
        result = {
            "summary": "",
            "evidence_level": "Medium",
            "findings": [],
            "sources": []
        }

        lines = synthesis.split('\n')
        current_section = None

        for line in lines:
            line = line.strip()
            if line.startswith("SUMMARY:"):
                result["summary"] = line.replace("SUMMARY:", "").strip()
                current_section = "summary"
            elif line.startswith("EVIDENCE_LEVEL:"):
                level = line.replace("EVIDENCE_LEVEL:", "").strip()
                if level in ["High", "Medium", "Low"]:
                    result["evidence_level"] = level
            elif line.startswith("KEY_FINDINGS:"):
                current_section = "findings"
            elif line.startswith("SOURCES:"):
                current_section = "sources"
            elif line.startswith("- ") or line.startswith("* "):
                if current_section == "findings":
                    result["findings"].append(line[2:])
                elif current_section == "sources":
                    result["sources"].append(line[2:])
            elif current_section == "summary" and line:
                result["summary"] += " " + line

        # If no structured format, use full text as summary
        if not result["summary"]:
            result["summary"] = synthesis

        return result

    def _calculate_confidence(self, documents: list) -> float:
        """Calculate overall confidence based on retrieved documents."""
        if not documents:
            return 0.0

        # Average relevance score of top documents
        scores = [doc["relevance_score"] for doc in documents[:3]]
        avg_score = sum(scores) / len(scores) if scores else 0.0

        # Boost if multiple relevant documents
        doc_boost = min(len(documents) * 0.1, 0.3)

        return min(avg_score + doc_boost, 1.0)
