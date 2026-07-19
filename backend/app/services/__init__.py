# Services module.
#
# These are the legacy/optional service integrations. Several pull in heavy,
# optional dependencies (PyMuPDF/`fitz`, vector stores, embedding models) that are
# not needed by the unified `app.service` API. Import them defensively so that a
# missing optional dependency degrades that one integration to unavailable rather
# than breaking every importer of this package (e.g. `manager.parser`, which only
# needs `llm_service`).
__all__ = []

for _name, _attr in [
    ("pdf_processor", "PDFProcessor"),
    ("embedding_service", "EmbeddingService"),
    ("vector_store", "VectorStore"),
    ("ollama_service", "OllamaService"),
    ("memory_service", "MemoryService"),
    ("paper_ingestion", "PaperIngestionPipeline"),
    ("rag_service", "RAGService"),
    ("llm_service", "LLMService"),
]:
    try:
        _mod = __import__(f"{__name__}.{_name}", fromlist=[_attr])
        globals()[_attr] = getattr(_mod, _attr)
        __all__.append(_attr)
    except Exception:  # optional dependency missing — skip this integration
        pass
