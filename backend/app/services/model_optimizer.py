"""Model optimization strategies for low-latency inference.

This module provides options for optimizing LLM inference speed.
"""
from dataclasses import dataclass
from typing import Optional
from enum import Enum


class ModelTier(str, Enum):
    """Model tiers by speed/quality tradeoff."""
    FAST = "fast"        # < 1 second, good for simple queries
    BALANCED = "balanced"  # 2-3 seconds, good quality
    QUALITY = "quality"   # 5-10 seconds, best quality


@dataclass
class ModelConfig:
    """Configuration for a model."""
    name: str
    tier: ModelTier
    avg_latency_ms: int
    context_window: int
    description: str


# Recommended Ollama models by speed
OLLAMA_MODELS = {
    # FAST tier - < 1 second responses
    "qwen2.5:0.5b": ModelConfig(
        name="qwen2.5:0.5b",
        tier=ModelTier.FAST,
        avg_latency_ms=300,
        context_window=8192,
        description="Ultra-fast, good for simple Q&A"
    ),
    "phi3:mini": ModelConfig(
        name="phi3:mini",
        tier=ModelTier.FAST,
        avg_latency_ms=500,
        context_window=4096,
        description="Fast Microsoft model, good reasoning"
    ),
    "gemma2:2b": ModelConfig(
        name="gemma2:2b",
        tier=ModelTier.FAST,
        avg_latency_ms=600,
        context_window=8192,
        description="Google's fast model"
    ),

    # BALANCED tier - 2-3 seconds
    "llama3.2": ModelConfig(
        name="llama3.2",
        tier=ModelTier.BALANCED,
        avg_latency_ms=2000,
        context_window=8192,
        description="Meta's latest, great balance"
    ),
    "mistral": ModelConfig(
        name="mistral",
        tier=ModelTier.BALANCED,
        avg_latency_ms=2500,
        context_window=8192,
        description="Excellent 7B model"
    ),
    "qwen2.5:7b": ModelConfig(
        name="qwen2.5:7b",
        tier=ModelTier.BALANCED,
        avg_latency_ms=3000,
        context_window=32768,
        description="Large context, multilingual"
    ),

    # QUALITY tier - 5-10+ seconds
    "llama3.1:70b": ModelConfig(
        name="llama3.1:70b",
        tier=ModelTier.QUALITY,
        avg_latency_ms=8000,
        context_window=8192,
        description="Best quality, needs GPU"
    ),
    "mixtral": ModelConfig(
        name="mixtral",
        tier=ModelTier.QUALITY,
        avg_latency_ms=6000,
        context_window=32768,
        description="MoE model, excellent quality"
    ),
}


class ModelRouter:
    """Routes queries to appropriate model based on complexity."""

    def __init__(
        self,
        fast_model: str = "phi3:mini",
        balanced_model: str = "llama3.2",
        quality_model: str = "mistral"
    ):
        """Initialize model router.

        Args:
            fast_model: Model for simple queries
            balanced_model: Model for typical queries
            quality_model: Model for complex queries
        """
        self.models = {
            ModelTier.FAST: fast_model,
            ModelTier.BALANCED: balanced_model,
            ModelTier.QUALITY: quality_model
        }

    def classify_query(self, query: str) -> ModelTier:
        """Classify query complexity.

        Args:
            query: User's query

        Returns:
            Appropriate model tier
        """
        query_lower = query.lower()

        # Simple queries -> FAST
        simple_patterns = [
            "what is lars",
            "what are the symptoms",
            "hi", "hello", "thanks",
            "how are you",
            "what can you help"
        ]
        if any(p in query_lower for p in simple_patterns):
            return ModelTier.FAST

        # Complex queries -> QUALITY
        complex_patterns = [
            "explain in detail",
            "compare",
            "analyze",
            "research shows",
            "evidence",
            "clinical trial",
            "multiple",
            "comprehensive"
        ]
        if any(p in query_lower for p in complex_patterns):
            return ModelTier.QUALITY

        # Default -> BALANCED
        return ModelTier.BALANCED

    def get_model(self, query: str) -> str:
        """Get appropriate model for query.

        Args:
            query: User's query

        Returns:
            Model name
        """
        tier = self.classify_query(query)
        return self.models[tier]


class LatencyOptimizer:
    """Strategies for reducing response latency."""

    @staticmethod
    def get_optimized_params(tier: ModelTier) -> dict:
        """Get optimized generation parameters for tier.

        Args:
            tier: Model tier

        Returns:
            Optimized parameters
        """
        params = {
            ModelTier.FAST: {
                "temperature": 0.5,
                "max_tokens": 500,      # Shorter responses
                "top_p": 0.9,
                "repeat_penalty": 1.1,
            },
            ModelTier.BALANCED: {
                "temperature": 0.7,
                "max_tokens": 1000,
                "top_p": 0.95,
                "repeat_penalty": 1.1,
            },
            ModelTier.QUALITY: {
                "temperature": 0.7,
                "max_tokens": 2000,
                "top_p": 0.95,
                "repeat_penalty": 1.1,
            }
        }
        return params[tier]

    @staticmethod
    def get_prompt_optimization(tier: ModelTier) -> dict:
        """Get prompt optimization for tier.

        Args:
            tier: Model tier

        Returns:
            Prompt optimization config
        """
        return {
            ModelTier.FAST: {
                "max_context_docs": 2,      # Fewer docs for speed
                "include_reasoning": False,  # Skip reasoning for speed
                "include_sources": True,
            },
            ModelTier.BALANCED: {
                "max_context_docs": 4,
                "include_reasoning": True,
                "include_sources": True,
            },
            ModelTier.QUALITY: {
                "max_context_docs": 6,
                "include_reasoning": True,
                "include_sources": True,
            }
        }[tier]


# Recommended configuration for different scenarios
DEPLOYMENT_CONFIGS = {
    "demo": {
        "description": "Fast responses for investor demos",
        "model": "phi3:mini",
        "streaming": True,
        "cache_enabled": True,
        "avg_latency": "< 1 second first token"
    },
    "production_cpu": {
        "description": "Production on CPU server",
        "model": "llama3.2",
        "streaming": True,
        "cache_enabled": True,
        "avg_latency": "2-3 seconds first token"
    },
    "production_gpu": {
        "description": "Production with GPU",
        "model": "mistral",
        "streaming": True,
        "cache_enabled": True,
        "avg_latency": "< 1 second first token"
    },
    "whatsapp": {
        "description": "WhatsApp bot (needs fast responses)",
        "model": "qwen2.5:0.5b",
        "streaming": False,  # WhatsApp doesn't support streaming
        "cache_enabled": True,
        "avg_latency": "< 500ms"
    }
}
