"""LLM router — local-first with free-tier fallbacks.

Routing policy (see docs/FREE-TIER.md):
  local (Ollama) → Groq (fast) → Gemini (quality) → OpenRouter (breadth)
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Literal

from openai import OpenAI

Provider = Literal["local", "groq", "gemini", "openrouter"]


@dataclass
class LLMResult:
    provider: Provider
    content: str


class LLMRouter:
    """Routes a chat request down the provider chain until one succeeds."""

    def __init__(self) -> None:
        self._clients: dict[str, OpenAI] = {}

    def _client(self, provider: Provider, base_url: str, key_env: str) -> OpenAI:
        if provider not in self._clients:
            self._clients[provider] = OpenAI(base_url=base_url, api_key=os.getenv(key_env, "local"))
        return self._clients[provider]

    def complete(self, system: str, user: str, model_env: str | None = None) -> LLMResult:
        chain: list[tuple[Provider, OpenAI, str | None]] = []

        if os.getenv("LLM_LOCAL_BASE_URL"):
            chain.append(
                (
                    self._client("local", os.getenv("LLM_LOCAL_BASE_URL", ""), "LOCAL"),
                    os.getenv("LLM_LOCAL_MODEL", ""),
                )
            )
        if os.getenv("GROQ_API_KEY"):
            chain.append(
                (
                    self._client("groq", "https://api.groq.com/openai/v1", "GROQ_API_KEY"),
                    os.getenv("GROQ_MODEL", ""),
                )
            )
        if os.getenv("GEMINI_API_KEY"):
            chain.append(
                (
                    self._client(
                        "gemini",
                        "https://generativelanguage.googleapis.com/v1beta/openai",
                        "GEMINI_API_KEY",
                    ),
                    os.getenv("GEMINI_MODEL", ""),
                )
            )
        if os.getenv("OPENROUTER_API_KEY"):
            chain.append(
                (
                    self._client(
                        "openrouter", "https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"
                    ),
                    os.getenv("OPENROUTER_MODEL", ""),
                )
            )

        for provider, client, model in chain:
            try:
                resp = client.chat.completions.create(
                    model=model or "gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": user},
                    ],
                    max_tokens=2048,
                )
                text = resp.choices[0].message.content or ""
                if text:
                    return LLMResult(provider=provider, content=text)
            except Exception as exc:
                print(f"[llm] {provider} failed: {exc}")
        raise RuntimeError("no LLM provider available (install Ollama or add a free-tier key)")
