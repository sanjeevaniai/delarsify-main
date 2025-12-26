"""Configuration settings for the backend."""
import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings."""

    # App settings
    app_name: str = "DeLARSify RAG Backend"
    debug: bool = True

    # Ollama settings
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.2"

    # Embedding settings
    embedding_model: str = "all-MiniLM-L6-v2"

    # ChromaDB settings
    chroma_persist_directory: str = "./data/chroma"
    chroma_collection_name: str = "lars_papers"

    # PDF settings
    papers_directory: str = "../papers_RAG"

    # Supabase settings (optional, for user profiles)
    supabase_url: str = ""
    supabase_key: str = ""

    # CORS
    allowed_origins: list = ["http://localhost:5173", "http://localhost:3000", "https://delarsify.netlify.app"]

    class Config:
        env_file = ".env"
        extra = "ignore"


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
