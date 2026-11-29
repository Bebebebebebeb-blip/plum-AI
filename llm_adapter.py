"""OpenRouter chat-completions adapter using only Python's standard library."""

import json
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class LLMAdapterError(Exception):
    """Raised when an LLM request fails."""


class LLMAdapter:
    VERSION = "0.1.0"
    ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"

    def __init__(
        self,
        api_key=None,
        model=None,
        timeout=45,
        max_tokens=500,
        temperature=0.7,
    ):
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        self.model = model or os.environ.get(
            "OPENROUTER_MODEL", "openrouter/free"
        )
        self.timeout = timeout
        self.max_tokens = max_tokens
        self.temperature = temperature

    @staticmethod
    def _error_text(payload):
        try:
            data = json.loads(payload)
            error = data.get("error", {})
            if isinstance(error, dict):
                return str(error.get("message", "Unknown API error"))
            return str(error)
        except (ValueError, TypeError):
            return "Invalid error response"

    def complete(self, messages):
        if not self.api_key:
            raise LLMAdapterError(
                "OPENROUTER_API_KEY environment variable is not set"
            )

        if not isinstance(messages, list) or not messages:
            raise ValueError("messages must be a non-empty list")

        clean_messages = []
        for item in messages:
            if not isinstance(item, dict):
                raise ValueError("Invalid message")

            role = item.get("role")
            content = item.get("content")

            if role not in {"system", "user", "assistant"}:
                raise ValueError("Unsupported message role")
            if not isinstance(content, str) or not content.strip():
                raise ValueError("Message content cannot be empty")

            clean_messages.append({
                "role": role,
                "content": content,
            })

        body = json.dumps({
            "model": self.model,
            "messages": clean_messages,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "stream": False,
        }, ensure_ascii=False).encode("utf-8")

        request = Request(
            self.ENDPOINT,
            data=body,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                raw = response.read()

        except HTTPError as exc:
            detail = self._error_text(exc.read())
            raise LLMAdapterError(
                f"OpenRouter HTTP {exc.code}: {detail}"
            ) from None

        except URLError as exc:
            raise LLMAdapterError(
                f"OpenRouter connection failed: {exc.reason}"
            ) from None

        try:
            data = json.loads(raw)
        except (ValueError, TypeError):
            raise LLMAdapterError("OpenRouter returned invalid JSON") from None

        if data.get("error"):
            error = data["error"]
            detail = (
                error.get("message", "Unknown API error")
                if isinstance(error, dict)
                else str(error)
            )
            raise LLMAdapterError(f"OpenRouter error: {detail}")

        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise LLMAdapterError("OpenRouter returned no choices")

        choice = choices[0]
        if choice.get("error"):
            raise LLMAdapterError("Model generation failed")

        message = choice.get("message", {})
        content = message.get("content")

        if not isinstance(content, str) or not content.strip():
            raise LLMAdapterError("Model returned an empty response")

        return content.strip()
