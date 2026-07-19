"""Pluggable LLM service — free-first, provider-agnostic.

Replaces the Ollama-only path with a single interface that supports:
  - "ollama"  : local dev (free, private, but not reachable from a hosted demo)
  - "groq"    : hosted free tier (Llama 3.x / others) — fast, generous free limits
  - "gemini"  : Google AI Studio free tier
  - "openai"  : paid fallback (also works for OpenAI-compatible endpoints)
  - "anthropic": paid fallback (Claude)

Provider + credentials are read from the environment so no keys live in code:
  LLM_PROVIDER=groq|gemini|ollama|openai|anthropic
  GROQ_API_KEY / GEMINI_API_KEY / OPENAI_API_KEY / ANTHROPIC_API_KEY
  LLM_MODEL (optional override)

The interface intentionally mirrors the old OllamaService (generate / chat /
health_check / close) so existing callers can swap to it with no changes.
"""
from __future__ import annotations

import os
from typing import Optional

import httpx


# Sensible free-tier defaults per provider
_DEFAULT_MODELS = {
    "ollama": "llama3.2",
    "groq": "llama-3.3-70b-versatile",
    "gemini": "gemini-1.5-flash",
    "openai": "gpt-4o-mini",
    "anthropic": "claude-3-5-sonnet-latest",
}


class LLMConfigError(RuntimeError):
    """Raised when the selected provider is missing required configuration."""


class LLMService:
    """Provider-agnostic chat/generation service."""

    def __init__(
        self,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: float = 120.0,
    ):
        self.provider = (provider or os.getenv("LLM_PROVIDER", "ollama")).lower().strip()
        if self.provider not in _DEFAULT_MODELS:
            raise LLMConfigError(
                f"Unknown LLM_PROVIDER '{self.provider}'. "
                f"Choose one of: {', '.join(_DEFAULT_MODELS)}"
            )

        self.model = model or os.getenv("LLM_MODEL") or _DEFAULT_MODELS[self.provider]
        self.api_key = api_key or self._env_key()
        self.base_url = base_url or self._default_base_url()
        self.client = httpx.AsyncClient(timeout=timeout)

    # ------------------------------------------------------------------ config

    def _env_key(self) -> str:
        return {
            "ollama": "",  # no key needed
            "groq": os.getenv("GROQ_API_KEY", ""),
            "gemini": os.getenv("GEMINI_API_KEY", ""),
            "openai": os.getenv("OPENAI_API_KEY", ""),
            "anthropic": os.getenv("ANTHROPIC_API_KEY", ""),
        }[self.provider]

    def _default_base_url(self) -> str:
        return {
            "ollama": os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
            "groq": "https://api.groq.com/openai/v1",
            "gemini": "https://generativelanguage.googleapis.com/v1beta",
            "openai": os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
            "anthropic": "https://api.anthropic.com/v1",
        }[self.provider]

    def _require_key(self):
        if self.provider != "ollama" and not self.api_key:
            raise LLMConfigError(
                f"Provider '{self.provider}' needs an API key. "
                f"Set {self.provider.upper()}_API_KEY in the environment."
            )

    # ------------------------------------------------------------------ public

    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.4,
        max_tokens: int = 1024,
    ) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        return await self.chat(messages, temperature=temperature, max_tokens=max_tokens)

    async def chat(
        self,
        messages: list[dict],
        temperature: float = 0.4,
        max_tokens: int = 1024,
    ) -> str:
        self._require_key()
        if self.provider == "ollama":
            return await self._chat_ollama(messages, temperature, max_tokens)
        if self.provider in ("groq", "openai"):
            return await self._chat_openai_compatible(messages, temperature, max_tokens)
        if self.provider == "gemini":
            return await self._chat_gemini(messages, temperature, max_tokens)
        if self.provider == "anthropic":
            return await self._chat_anthropic(messages, temperature, max_tokens)
        raise LLMConfigError(f"Unhandled provider {self.provider}")

    # ---------------------------------------------------------------- backends

    async def _chat_ollama(self, messages, temperature, max_tokens) -> str:
        r = await self.client.post(
            f"{self.base_url}/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            },
        )
        r.raise_for_status()
        return r.json()["message"]["content"]

    async def _chat_openai_compatible(self, messages, temperature, max_tokens) -> str:
        # Works for Groq and OpenAI (Groq exposes an OpenAI-compatible API)
        r = await self.client.post(
            f"{self.base_url}/chat/completions",
            headers={"Authorization": f"Bearer {self.api_key}"},
            json={
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

    async def _chat_gemini(self, messages, temperature, max_tokens) -> str:
        # Fold any system messages into a leading instruction; map roles.
        system_txt = "\n".join(m["content"] for m in messages if m["role"] == "system")
        contents = []
        for m in messages:
            if m["role"] == "system":
                continue
            contents.append({
                "role": "user" if m["role"] == "user" else "model",
                "parts": [{"text": m["content"]}],
            })
        body = {
            "contents": contents,
            "generationConfig": {"temperature": temperature, "maxOutputTokens": max_tokens},
        }
        if system_txt:
            body["systemInstruction"] = {"parts": [{"text": system_txt}]}
        r = await self.client.post(
            f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}",
            json=body,
        )
        r.raise_for_status()
        data = r.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]

    async def _chat_anthropic(self, messages, temperature, max_tokens) -> str:
        system_txt = "\n".join(m["content"] for m in messages if m["role"] == "system")
        turns = [m for m in messages if m["role"] != "system"]
        r = await self.client.post(
            f"{self.base_url}/messages",
            headers={
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
            },
            json={
                "model": self.model,
                "system": system_txt or None,
                "messages": turns,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
        )
        r.raise_for_status()
        data = r.json()
        return "".join(block.get("text", "") for block in data["content"])

    # ---------------------------------------------------------------- health

    async def health_check(self) -> dict:
        """Return provider readiness without throwing."""
        info = {"provider": self.provider, "model": self.model, "ready": False, "detail": ""}
        try:
            if self.provider == "ollama":
                r = await self.client.get(f"{self.base_url}/api/tags")
                r.raise_for_status()
                models = [m["name"] for m in r.json().get("models", [])]
                info["ready"] = any(self.model in m for m in models)
                info["detail"] = "ok" if info["ready"] else f"model not pulled; have {models}"
            else:
                if not self.api_key:
                    info["detail"] = f"missing {self.provider.upper()}_API_KEY"
                else:
                    info["ready"] = True
                    info["detail"] = "key present"
        except Exception as e:  # noqa: BLE001
            info["detail"] = f"{type(e).__name__}: {e}"
        return info

    async def close(self):
        await self.client.aclose()
