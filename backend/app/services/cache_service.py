"""Caching service for low-latency responses.

Implements multiple caching layers:
1. Embedding cache - avoid re-computing embeddings
2. Query cache - cache frequent question/answer pairs
3. Document cache - cache retrieved documents
"""
import hashlib
import json
import time
from pathlib import Path
from typing import Optional, Any
from dataclasses import dataclass, asdict
from collections import OrderedDict
import threading


@dataclass
class CacheEntry:
    """Cache entry with metadata."""
    key: str
    value: Any
    created_at: float
    expires_at: float
    hit_count: int = 0


class LRUCache:
    """Thread-safe LRU cache with TTL support."""

    def __init__(self, max_size: int = 1000, default_ttl: int = 3600):
        """Initialize LRU cache.

        Args:
            max_size: Maximum number of entries
            default_ttl: Default time-to-live in seconds
        """
        self.max_size = max_size
        self.default_ttl = default_ttl
        self.cache: OrderedDict[str, CacheEntry] = OrderedDict()
        self.lock = threading.RLock()

    def _hash_key(self, key: str) -> str:
        """Create hash key."""
        return hashlib.sha256(key.encode()).hexdigest()[:32]

    def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        hashed = self._hash_key(key)

        with self.lock:
            if hashed not in self.cache:
                return None

            entry = self.cache[hashed]

            # Check expiration
            if time.time() > entry.expires_at:
                del self.cache[hashed]
                return None

            # Update hit count and move to end (most recent)
            entry.hit_count += 1
            self.cache.move_to_end(hashed)

            return entry.value

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> None:
        """Set value in cache."""
        hashed = self._hash_key(key)
        ttl = ttl or self.default_ttl

        with self.lock:
            # Remove oldest if at capacity
            while len(self.cache) >= self.max_size:
                self.cache.popitem(last=False)

            self.cache[hashed] = CacheEntry(
                key=hashed,
                value=value,
                created_at=time.time(),
                expires_at=time.time() + ttl,
                hit_count=0
            )

    def delete(self, key: str) -> bool:
        """Delete from cache."""
        hashed = self._hash_key(key)
        with self.lock:
            if hashed in self.cache:
                del self.cache[hashed]
                return True
            return False

    def clear(self) -> None:
        """Clear all cache entries."""
        with self.lock:
            self.cache.clear()

    def stats(self) -> dict:
        """Get cache statistics."""
        with self.lock:
            total_hits = sum(e.hit_count for e in self.cache.values())
            return {
                "size": len(self.cache),
                "max_size": self.max_size,
                "total_hits": total_hits,
                "default_ttl": self.default_ttl
            }


class EmbeddingCache:
    """Cache for embeddings to avoid recomputation."""

    def __init__(self, cache_dir: str = "./data/cache/embeddings"):
        """Initialize embedding cache.

        Args:
            cache_dir: Directory for persistent cache
        """
        self.memory_cache = LRUCache(max_size=5000, default_ttl=86400)  # 24h
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_key(self, text: str, model: str) -> str:
        """Generate cache key for text+model."""
        return f"{model}:{text}"

    def get(self, text: str, model: str = "default") -> Optional[list[float]]:
        """Get cached embedding."""
        key = self._get_cache_key(text, model)

        # Try memory cache first
        result = self.memory_cache.get(key)
        if result is not None:
            return result

        # Try disk cache
        hashed = hashlib.sha256(key.encode()).hexdigest()
        cache_file = self.cache_dir / f"{hashed}.json"

        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    # Add to memory cache
                    self.memory_cache.set(key, data["embedding"])
                    return data["embedding"]
            except Exception:
                pass

        return None

    def set(self, text: str, embedding: list[float], model: str = "default") -> None:
        """Cache an embedding."""
        key = self._get_cache_key(text, model)

        # Memory cache
        self.memory_cache.set(key, embedding)

        # Disk cache for persistence
        hashed = hashlib.sha256(key.encode()).hexdigest()
        cache_file = self.cache_dir / f"{hashed}.json"

        try:
            with open(cache_file, 'w') as f:
                json.dump({
                    "text_hash": hashed,
                    "model": model,
                    "embedding": embedding,
                    "created_at": time.time()
                }, f)
        except Exception:
            pass


class ResponseCache:
    """Cache for full responses to common queries."""

    def __init__(self, cache_dir: str = "./data/cache/responses"):
        """Initialize response cache.

        Args:
            cache_dir: Directory for persistent cache
        """
        self.memory_cache = LRUCache(max_size=500, default_ttl=3600)  # 1h
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

        # Pre-load common queries
        self.common_queries = self._load_common_queries()

    def _load_common_queries(self) -> dict:
        """Load pre-computed responses for common queries."""
        common_file = self.cache_dir / "common_queries.json"
        if common_file.exists():
            try:
                with open(common_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        return {}

    def _normalize_query(self, query: str) -> str:
        """Normalize query for matching."""
        # Lowercase, remove extra spaces, remove punctuation
        import re
        normalized = query.lower().strip()
        normalized = re.sub(r'[^\w\s]', '', normalized)
        normalized = re.sub(r'\s+', ' ', normalized)
        return normalized

    def _get_cache_key(self, query: str, user_role: str) -> str:
        """Generate cache key."""
        normalized = self._normalize_query(query)
        return f"{user_role}:{normalized}"

    def get(self, query: str, user_role: str = "survivor") -> Optional[dict]:
        """Get cached response."""
        key = self._get_cache_key(query, user_role)

        # Check common queries first (instant response)
        normalized = self._normalize_query(query)
        if normalized in self.common_queries:
            return self.common_queries[normalized]

        # Check memory cache
        return self.memory_cache.get(key)

    def set(self, query: str, response: dict, user_role: str = "survivor") -> None:
        """Cache a response."""
        key = self._get_cache_key(query, user_role)
        self.memory_cache.set(key, response)

    def add_common_query(self, query: str, response: dict) -> None:
        """Add a pre-computed common query response."""
        normalized = self._normalize_query(query)
        self.common_queries[normalized] = response

        # Persist
        common_file = self.cache_dir / "common_queries.json"
        try:
            with open(common_file, 'w') as f:
                json.dump(self.common_queries, f, indent=2)
        except Exception:
            pass


class CacheService:
    """Unified cache service for all caching needs."""

    def __init__(self, cache_dir: str = "./data/cache"):
        """Initialize all cache layers."""
        self.embedding_cache = EmbeddingCache(f"{cache_dir}/embeddings")
        self.response_cache = ResponseCache(f"{cache_dir}/responses")
        self.document_cache = LRUCache(max_size=1000, default_ttl=7200)  # 2h

        # Pre-populate common LARS queries
        self._init_common_queries()

    def _init_common_queries(self):
        """Initialize common query cache with pre-computed responses."""
        common_queries = [
            "what is lars",
            "what are lars symptoms",
            "how to manage lars",
            "dietary recommendations for lars",
            "what helps with urgency",
            "what helps with clustering",
            "pelvic floor exercises",
            "lars score meaning",
            "will lars get better",
            "how long does lars last"
        ]

        # These will be populated on first query
        for query in common_queries:
            if not self.response_cache.get(query):
                # Mark as "to be cached on first hit"
                pass

    def stats(self) -> dict:
        """Get all cache statistics."""
        return {
            "embedding_cache": self.embedding_cache.memory_cache.stats(),
            "response_cache": self.response_cache.memory_cache.stats(),
            "document_cache": self.document_cache.stats(),
            "common_queries_count": len(self.response_cache.common_queries)
        }
