"""PDF processing service using PyMuPDF."""
import os
import re
from pathlib import Path
from typing import Optional
import fitz  # PyMuPDF


class PDFProcessor:
    """Process PDF documents and extract text content."""

    def __init__(self, papers_directory: str = "../papers_RAG"):
        self.papers_directory = Path(papers_directory)

    def extract_text(self, pdf_path: str) -> str:
        """Extract text from a PDF file."""
        doc = fitz.open(pdf_path)
        text = ""
        for page in doc:
            text += page.get_text()
        doc.close()
        return self._clean_text(text)

    def _clean_text(self, text: str) -> str:
        """Clean extracted text."""
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove page numbers and headers/footers patterns
        text = re.sub(r'\n\d+\n', '\n', text)
        return text.strip()

    def extract_metadata(self, pdf_path: str) -> dict:
        """Extract metadata from PDF."""
        doc = fitz.open(pdf_path)
        metadata = doc.metadata
        doc.close()
        return {
            "title": metadata.get("title", ""),
            "author": metadata.get("author", ""),
            "subject": metadata.get("subject", ""),
            "keywords": metadata.get("keywords", ""),
            "creation_date": metadata.get("creationDate", ""),
        }

    def chunk_text(
        self,
        text: str,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ) -> list[dict]:
        """Split text into overlapping chunks for embedding."""
        chunks = []
        words = text.split()

        if not words:
            return chunks

        current_pos = 0
        chunk_id = 0

        while current_pos < len(words):
            # Get chunk words
            end_pos = min(current_pos + chunk_size, len(words))
            chunk_words = words[current_pos:end_pos]
            chunk_text = " ".join(chunk_words)

            chunks.append({
                "id": chunk_id,
                "text": chunk_text,
                "start_word": current_pos,
                "end_word": end_pos,
                "word_count": len(chunk_words)
            })

            chunk_id += 1
            current_pos += chunk_size - chunk_overlap

            # Prevent infinite loop
            if current_pos >= len(words) - chunk_overlap:
                break

        return chunks

    def process_paper(self, pdf_path: str) -> dict:
        """Process a single paper and return structured data."""
        path = Path(pdf_path)

        text = self.extract_text(pdf_path)
        metadata = self.extract_metadata(pdf_path)
        chunks = self.chunk_text(text)

        return {
            "filename": path.name,
            "filepath": str(path),
            "text": text,
            "metadata": metadata,
            "chunks": chunks,
            "total_chunks": len(chunks),
            "word_count": len(text.split())
        }

    def process_all_papers(self) -> list[dict]:
        """Process all PDF files in the papers directory."""
        papers = []

        if not self.papers_directory.exists():
            print(f"Papers directory not found: {self.papers_directory}")
            return papers

        pdf_files = sorted(self.papers_directory.glob("*.pdf"))

        for pdf_path in pdf_files:
            try:
                print(f"Processing: {pdf_path.name}")
                paper = self.process_paper(str(pdf_path))
                papers.append(paper)
            except Exception as e:
                print(f"Error processing {pdf_path.name}: {e}")

        print(f"Processed {len(papers)} papers")
        return papers
