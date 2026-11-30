from __future__ import annotations

import json
import re
from typing import Any

import httpx

from ..config import settings


class ModelUnavailable(RuntimeError):
    pass


class OpenAICompatibleClient:
    def __init__(self) -> None:
        self.base_url = settings.llm_base_url
        self.model = settings.llm_model
        self.api_key = settings.llm_api_key
        self.timeout = settings.llm_timeout_seconds

    async def complete(self, messages: list[dict[str, str]], temperature: float = 0.2) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "stream": False,
	    "reasoning_effort": "none",
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key and self.api_key.lower() != "none":
            headers["Authorization"] = f"Bearer {self.api_key}"
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions", json=payload, headers=headers
                )
                response.raise_for_status()
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                if isinstance(content, list):
                    content = "".join(
                        part.get("text", "") for part in content if isinstance(part, dict)
                    )
                if not isinstance(content, str) or not content.strip():
                    raise ModelUnavailable("Model returned an empty response")
                return self.strip_thinking(content).strip()
        except (httpx.HTTPError, KeyError, IndexError, ValueError, TypeError) as exc:
            raise ModelUnavailable(f"Local model request failed ({type(exc).__name__}): {exc!r}") from exc

    @staticmethod
    def strip_thinking(text: str) -> str:
        # Qwen variants may return a <think>...</think> section despite the prompt.
        text = re.sub(r"<think>.*?</think>", "", text, flags=re.IGNORECASE | re.DOTALL)
        text = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text, flags=re.IGNORECASE)
        return text.strip()
