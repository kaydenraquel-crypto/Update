"""
Unified LLM provider for SuperNova

Supports multiple backends controlled via env vars:
- SUPER_NOVA_LLM_PROVIDER: anthropic|openai|ollama (default: anthropic)
- SUPER_NOVA_LLM_MODEL: model name, e.g., claude-3-5-sonnet-20241022, gpt-4o-mini, llama3.1:8b-instruct

All methods are async and return plain text.
"""

from __future__ import annotations

import os
import json
import logging
import asyncio
from typing import Optional

import requests

# Optional imports guarded for graceful fallback
try:
    from langchain_anthropic import ChatAnthropic
    from langchain_core.messages import SystemMessage, HumanMessage
except Exception:
    ChatAnthropic = None
    SystemMessage = None
    HumanMessage = None

try:
    from openai import OpenAI as OpenAIClient
except Exception:
    OpenAIClient = None

logger = logging.getLogger(__name__)


class LLMProvider:
    def __init__(self,
                 provider: Optional[str] = None,
                 model: Optional[str] = None,
                 temperature: float = 0.2,
                 max_tokens: int = 4000):
        self.provider = (provider or os.getenv("SUPER_NOVA_LLM_PROVIDER", "anthropic")).lower()
        self.model = model or os.getenv("SUPER_NOVA_LLM_MODEL", "claude-3-5-sonnet-20241022")
        self.temperature = float(os.getenv("SUPER_NOVA_LLM_TEMPERATURE", str(temperature)))
        self.max_tokens = int(os.getenv("SUPER_NOVA_LLM_MAX_TOKENS", str(max_tokens)))

        # Initialize provider-specific clients
        self._anthropic = None
        self._openai = None

        if self.provider == "anthropic" and ChatAnthropic is not None and os.getenv("CLAUDE_API_KEY"):
            try:
                self._anthropic = ChatAnthropic(
                    model=self.model,
                    api_key=os.getenv("CLAUDE_API_KEY"),
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                )
            except Exception as e:
                logger.warning(f"Failed to init Anthropic client: {e}")

        if self.provider == "openai" and OpenAIClient is not None and os.getenv("OPENAI_API_KEY"):
            try:
                # Respect custom base URL if using vLLM/OpenAI-compatible server
                base_url = os.getenv("OPENAI_BASE_URL")
                self._openai = OpenAIClient(api_key=os.getenv("OPENAI_API_KEY"), base_url=base_url) if base_url else OpenAIClient(api_key=os.getenv("OPENAI_API_KEY"))
            except Exception as e:
                logger.warning(f"Failed to init OpenAI client: {e}")

        logger.info(f"LLMProvider initialized: provider={self.provider}, model={self.model}")

    async def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Generate text from the configured provider."""
        if self.provider == "anthropic" and self._anthropic is not None and SystemMessage is not None:
            try:
                resp = await self._anthropic.ainvoke([
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_prompt),
                ])
                return getattr(resp, "content", "")
            except Exception as e:
                logger.error(f"Anthropic error: {e}")

        if self.provider == "openai" and self._openai is not None:
            try:
                # Use OpenAI chat completions
                resp = await asyncio.to_thread(
                    self._openai.chat.completions.create,
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                )
                return resp.choices[0].message.content
            except Exception as e:
                logger.error(f"OpenAI error: {e}")

        if self.provider == "ollama":
            # Call local Ollama REST API
            base = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            url = f"{base.rstrip('/')}/api/chat"
            try:
                payload = {
                    "model": self.model or "llama3.1:8b-instruct",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    "stream": False,
                    "options": {
                        "temperature": self.temperature,
                    },
                }
                resp = await asyncio.to_thread(requests.post, url, json=payload, timeout=120)
                resp.raise_for_status()
                data = resp.json()
                # Ollama returns an array of messages or a single message in "message"
                if isinstance(data, dict) and "message" in data:
                    return data["message"].get("content", "")
                return json.dumps(data)
            except Exception as e:
                logger.error(f"Ollama error: {e}")

        # Fallback
        logger.warning("LLMProvider falling back to placeholder response")
        return "[LLM unavailable] Please configure Anthropic, OpenAI, or Ollama."

