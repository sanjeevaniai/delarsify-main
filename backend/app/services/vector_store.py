"""Vector store service using ChromaDB."""
import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import Optional
import os


class VectorStore:
    """ChromaDB vector store for document storage and retrieval."""

    def __init__(
        self,
        persist_directory: str = "./data/chroma",
        collection_name: str = "lars_papers"
    ):
        """Initialize ChromaDB client and collection."""
        self.persist_directory = persist_directory
        self.collection_name = collection_name

        # Ensure directory exists
        os.makedirs(persist_directory, exist_ok=True)

        # Initialize ChromaDB with persistence
        self.client = chromadb.PersistentClient(
            path=persist_directory,
            settings=ChromaSettings(anonymized_telemetry=False)
        )

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "LARS research papers"}
        )

        print(f"Vector store initialized. Collection: {collection_name}")
        print(f"Existing documents: {self.collection.count()}")

    def add_documents(
        self,
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: list[dict],
        ids: list[str]
    ) -> None:
        """Add documents to the collection."""
        self.collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
        print(f"Added {len(documents)} documents. Total: {self.collection.count()}")

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 5,
        where: Optional[dict] = None
    ) -> dict:
        """Search for similar documents."""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where,
            include=["documents", "metadatas", "distances"]
        )
        return results

    def search_by_text(
        self,
        query_text: str,
        n_results: int = 5,
        where: Optional[dict] = None
    ) -> dict:
        """Search using text (requires embedding function in collection)."""
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results,
            where=where,
            include=["documents", "metadatas", "distances"]
        )
        return results

    def get_document(self, doc_id: str) -> Optional[dict]:
        """Get a specific document by ID."""
        result = self.collection.get(ids=[doc_id], include=["documents", "metadatas"])
        if result["documents"]:
            return {
                "id": doc_id,
                "document": result["documents"][0],
                "metadata": result["metadatas"][0] if result["metadatas"] else {}
            }
        return None

    def delete_collection(self) -> None:
        """Delete the entire collection."""
        self.client.delete_collection(self.collection_name)
        print(f"Deleted collection: {self.collection_name}")

    def get_stats(self) -> dict:
        """Get collection statistics."""
        return {
            "collection_name": self.collection_name,
            "document_count": self.collection.count(),
            "persist_directory": self.persist_directory
        }

    def clear(self) -> None:
        """Clear all documents from collection."""
        # Get all IDs
        all_ids = self.collection.get()["ids"]
        if all_ids:
            self.collection.delete(ids=all_ids)
        print("Collection cleared")
