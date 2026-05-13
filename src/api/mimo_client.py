"""MiMo API client with streaming support."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import AsyncIterator, Optional

import httpx


@dataclass
class MimoConfig:
    api_key: str = ""
    api_base: str = "https://api.xiaomimimo.com/v1"
    model: str = "mimo-v2.5-chat"
    max_tokens: int = 4096
    temperature: float = 0.3
    timeout: float = 120.0

    def __post_init__(self):
        if not self.api_key:
            self.api_key = os.environ.get("MIMO_API_KEY", "")


@dataclass
class ChatMessage:
    role: str
    content: str


@dataclass
class StreamDelta:
    content: str = ""
    finish_reason: Optional[str] = None


class MimoClient:
    """Async client for Xiaomi MiMo API (OpenAI-compatible)."""

    def __init__(self, config: MimoConfig | None = None):
        self.config = config or MimoConfig()
        self._client = httpx.AsyncClient(
            base_url=self.config.api_base,
            headers={
                "Authorization": f"Bearer {self.config.api_key}",
                "Content-Type": "application/json",
            },
            timeout=httpx.Timeout(self.config.timeout),
        )

    async def chat(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        """Single-shot chat completion."""
        payload = {
            "model": self.config.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature or self.config.temperature,
            "max_tokens": max_tokens or self.config.max_tokens,
        }
        resp = await self._client.post("/chat/completions", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    async def stream(
        self,
        messages: list[ChatMessage],
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[StreamDelta]:
        """Streaming chat completion."""
        payload = {
            "model": self.config.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "temperature": temperature or self.config.temperature,
            "max_tokens": max_tokens or self.config.max_tokens,
            "stream": True,
        }
        async with self._client.stream("POST", "/chat/completions", json=payload) as resp:
            resp.raise_for_status()
            async for line in resp.aiter_lines():
                if not line.startswith("data: "):
                    continue
                data_str = line[6:]
                if data_str.strip() == "[DONE]":
                    break
                try:
                    chunk = json.loads(data_str)
                    delta = chunk["choices"][0].get("delta", {})
                    yield StreamDelta(
                        content=delta.get("content", ""),
                        finish_reason=chunk["choices"][0].get("finish_reason"),
                    )
                except (json.JSONDecodeError, KeyError):
                    continue

    async def close(self):
        await self._client.aclose()
