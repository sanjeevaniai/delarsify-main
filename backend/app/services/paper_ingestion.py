"""Scalable Paper Ingestion Pipeline.

This pipeline handles:
1. Processing new research papers (PDFs)
2. Extracting text and metadata
3. Chunking and embedding
4. Storing in vector database
5. Continuous updates as new research is published

Designed to scale as the LARS research corpus grows.
"""
import os
import hashlib
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Generator
from dataclasses import dataclass, asdict

from .pdf_processor import PDFProcessor
from .embedding_service import EmbeddingService
from .vector_store import VectorStore


@dataclass
class PaperMetadata:
    """Metadata for an ingested paper."""
    paper_id: str
    filename: str
    title: str
    file_hash: str
    ingestion_date: str
    chunk_count: int
    word_count: int
    status: str  # pending, processed, failed
    error: Optional[str] = None


class PaperIngestionPipeline:
    """Scalable pipeline for ingesting research papers."""

    def __init__(
        self,
        papers_directory: str = "../papers_RAG",
        embedding_service: Optional[EmbeddingService] = None,
        vector_store: Optional[VectorStore] = None,
        metadata_file: str = "./data/paper_metadata.json",
        chunk_size: int = 500,
        chunk_overlap: int = 100
    ):
        """Initialize the ingestion pipeline.

        Args:
            papers_directory: Directory containing PDF files
            embedding_service: Embedding service instance
            vector_store: Vector store instance
            metadata_file: Path to metadata tracking file
            chunk_size: Words per chunk
            chunk_overlap: Overlap between chunks
        """
        self.papers_directory = Path(papers_directory)
        self.metadata_file = Path(metadata_file)
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Initialize services
        self.pdf_processor = PDFProcessor(papers_directory)
        self.embedding_service = embedding_service or EmbeddingService()
        self.vector_store = vector_store or VectorStore()

        # Load existing metadata
        self.metadata: dict[str, PaperMetadata] = self._load_metadata()

        # Ensure data directory exists
        self.metadata_file.parent.mkdir(parents=True, exist_ok=True)

    def _load_metadata(self) -> dict[str, PaperMetadata]:
        """Load paper metadata from file."""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                data = json.load(f)
                return {
                    k: PaperMetadata(**v) for k, v in data.items()
                }
        return {}

    def _save_metadata(self) -> None:
        """Save paper metadata to file."""
        with open(self.metadata_file, 'w') as f:
            data = {k: asdict(v) for k, v in self.metadata.items()}
            json.dump(data, f, indent=2)

    def _compute_file_hash(self, filepath: Path) -> str:
        """Compute hash of file for change detection."""
        hasher = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                hasher.update(chunk)
        return hasher.hexdigest()[:16]

    def _generate_paper_id(self, filename: str) -> str:
        """Generate unique paper ID."""
        name = Path(filename).stem
        return f"paper_{name}_{datetime.now().strftime('%Y%m%d')}"

    def discover_new_papers(self) -> list[Path]:
        """Discover papers that haven't been ingested yet.

        Returns:
            List of paths to new/updated papers
        """
        new_papers = []

        if not self.papers_directory.exists():
            print(f"Papers directory not found: {self.papers_directory}")
            return new_papers

        for pdf_path in self.papers_directory.glob("*.pdf"):
            file_hash = self._compute_file_hash(pdf_path)

            # Check if already processed with same hash
            existing = self.metadata.get(pdf_path.name)
            if existing and existing.file_hash == file_hash and existing.status == "processed":
                continue

            new_papers.append(pdf_path)

        return new_papers

    def ingest_paper(self, pdf_path: Path) -> PaperMetadata:
        """Ingest a single paper into the vector store.

        Args:
            pdf_path: Path to PDF file

        Returns:
            Paper metadata
        """
        filename = pdf_path.name
        paper_id = self._generate_paper_id(filename)
        file_hash = self._compute_file_hash(pdf_path)

        print(f"Ingesting: {filename}")

        try:
            # Step 1: Extract text from PDF
            text = self.pdf_processor.extract_text(str(pdf_path))
            pdf_metadata = self.pdf_processor.extract_metadata(str(pdf_path))

            # Get title from metadata or filename
            title = pdf_metadata.get("title") or filename.replace(".pdf", "").replace("_", " ")

            # Step 2: Chunk the text
            chunks = self.pdf_processor.chunk_text(
                text,
                chunk_size=self.chunk_size,
                chunk_overlap=self.chunk_overlap
            )

            if not chunks:
                raise ValueError("No text chunks extracted from PDF")

            # Step 3: Generate embeddings for all chunks
            chunk_texts = [c["text"] for c in chunks]
            embeddings = self.embedding_service.embed_texts(chunk_texts)

            # Step 4: Prepare documents for vector store
            documents = []
            metadatas = []
            ids = []

            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                doc_id = f"{paper_id}_chunk_{i}"

                documents.append(chunk["text"])
                metadatas.append({
                    "paper_id": paper_id,
                    "source": title,
                    "filename": filename,
                    "chunk_index": i,
                    "total_chunks": len(chunks),
                    "word_count": chunk["word_count"],
                    "document_type": "research_paper"
                })
                ids.append(doc_id)

            # Step 5: Add to vector store
            self.vector_store.add_documents(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )

            # Step 6: Update metadata
            metadata = PaperMetadata(
                paper_id=paper_id,
                filename=filename,
                title=title,
                file_hash=file_hash,
                ingestion_date=datetime.now().isoformat(),
                chunk_count=len(chunks),
                word_count=len(text.split()),
                status="processed"
            )

            self.metadata[filename] = metadata
            self._save_metadata()

            print(f"  ✓ Ingested {len(chunks)} chunks from {filename}")
            return metadata

        except Exception as e:
            print(f"  ✗ Error processing {filename}: {e}")

            # Record failure
            metadata = PaperMetadata(
                paper_id=paper_id,
                filename=filename,
                title=filename,
                file_hash=file_hash,
                ingestion_date=datetime.now().isoformat(),
                chunk_count=0,
                word_count=0,
                status="failed",
                error=str(e)
            )

            self.metadata[filename] = metadata
            self._save_metadata()

            return metadata

    def ingest_all(self, force: bool = False) -> dict:
        """Ingest all papers from the directory.

        Args:
            force: If True, re-ingest even previously processed papers

        Returns:
            Summary of ingestion results
        """
        if force:
            # Clear existing metadata to force re-ingestion
            self.metadata = {}
            self.vector_store.clear()

        papers = self.discover_new_papers()

        if not papers:
            print("No new papers to ingest")
            return {
                "processed": 0,
                "failed": 0,
                "skipped": len(self.metadata),
                "total_chunks": self.vector_store.collection.count()
            }

        print(f"Found {len(papers)} papers to ingest")

        results = {"processed": 0, "failed": 0, "papers": []}

        for pdf_path in papers:
            metadata = self.ingest_paper(pdf_path)
            results["papers"].append(asdict(metadata))

            if metadata.status == "processed":
                results["processed"] += 1
            else:
                results["failed"] += 1

        results["total_chunks"] = self.vector_store.collection.count()

        print(f"\nIngestion complete:")
        print(f"  Processed: {results['processed']}")
        print(f"  Failed: {results['failed']}")
        print(f"  Total chunks in store: {results['total_chunks']}")

        return results

    def add_paper_from_url(self, url: str, filename: Optional[str] = None) -> PaperMetadata:
        """Download and ingest a paper from URL.

        Args:
            url: URL to PDF file
            filename: Optional filename to save as

        Returns:
            Paper metadata
        """
        import httpx

        if not filename:
            filename = url.split("/")[-1]
            if not filename.endswith(".pdf"):
                filename += ".pdf"

        filepath = self.papers_directory / filename

        print(f"Downloading: {url}")

        # Download the PDF
        with httpx.Client(follow_redirects=True) as client:
            response = client.get(url)
            response.raise_for_status()

            with open(filepath, 'wb') as f:
                f.write(response.content)

        print(f"  Saved to: {filepath}")

        # Ingest the downloaded paper
        return self.ingest_paper(filepath)

    def get_stats(self) -> dict:
        """Get pipeline statistics.

        Returns:
            Statistics dictionary
        """
        processed = sum(1 for m in self.metadata.values() if m.status == "processed")
        failed = sum(1 for m in self.metadata.values() if m.status == "failed")
        total_chunks = sum(m.chunk_count for m in self.metadata.values() if m.status == "processed")

        return {
            "papers_processed": processed,
            "papers_failed": failed,
            "total_chunks": total_chunks,
            "vector_store_count": self.vector_store.collection.count(),
            "papers_directory": str(self.papers_directory),
            "papers": [
                {
                    "filename": m.filename,
                    "title": m.title,
                    "chunks": m.chunk_count,
                    "status": m.status
                }
                for m in self.metadata.values()
            ]
        }

    def search_papers(self, query: str, n_results: int = 5) -> list[dict]:
        """Search ingested papers.

        Args:
            query: Search query
            n_results: Number of results

        Returns:
            List of matching chunks with metadata
        """
        query_embedding = self.embedding_service.embed_query(query)

        results = self.vector_store.search(
            query_embedding=query_embedding,
            n_results=n_results
        )

        matches = []
        if results and results.get("documents") and results["documents"][0]:
            for i, doc in enumerate(results["documents"][0]):
                metadata = results["metadatas"][0][i] if results.get("metadatas") else {}
                distance = results["distances"][0][i] if results.get("distances") else 0

                matches.append({
                    "content": doc,
                    "source": metadata.get("source", "Unknown"),
                    "paper_id": metadata.get("paper_id"),
                    "chunk_index": metadata.get("chunk_index"),
                    "relevance_score": 1 - distance
                })

        return matches


# CLI for standalone ingestion
if __name__ == "__main__":
    import sys

    pipeline = PaperIngestionPipeline()

    if len(sys.argv) > 1 and sys.argv[1] == "--force":
        results = pipeline.ingest_all(force=True)
    else:
        results = pipeline.ingest_all()

    print("\nPipeline stats:")
    print(json.dumps(pipeline.get_stats(), indent=2))
