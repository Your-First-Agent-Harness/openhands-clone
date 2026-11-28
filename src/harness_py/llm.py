"""OpenAI-compatible chat completions client(D10), stdlib-only and mockable."""

from __future__ import annotations

import asyncio
import json
from collections.abc import AsyncIterator, Callable, Iterator, Mapping
from dataclasses import dataclass
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class ResponseLike(Protocol):
    def __iter__(self) -> Iterator[bytes]: ...
    def close(self) -> None: ...


class LLMError(RuntimeError):
    pass


class LLMHTTPError(LLMError):
    def __init__(self, status: int, body: str) -> None:
        super().__init__(f"llm request failed: HTTP {status}")
        self.status = status
        self.body = body


@dataclass(frozen=True, slots=True)
class LLMConfig:
    base_url: str
    api_key: str
    model: str
    timeout_seconds: float = 60.0


@dataclass(frozen=True, slots=True)
class ChatDelta:
    text: str = ""
    finish_reason: str | None = None


def _parse_sse_line(line: str) -> ChatDelta | None:
    if not line.startswith("data:"):
        return None
    data = line[5:].strip()
    if data == "[DONE]":
        return ChatDelta(finish_reason="stop")
    try:
        payload = json.loads(data)
    except json.JSONDecodeError:
        return None
    choices = payload.get("choices", [])
    if not choices:
        return None
    choice = choices[0]
    delta = choice.get("delta", {})
    return ChatDelta(str(delta.get("content") or ""), choice.get("finish_reason"))


class OpenAICompatibleClient:
    def __init__(
        self,
        config: LLMConfig,
        *,
        opener: Callable[..., ResponseLike] = urlopen,
    ) -> None:
        self.config = config
        self._opener = opener

    async def stream_chat(
        self, messages: list[Mapping[str, object]], *, temperature: float | None = None
    ) -> AsyncIterator[ChatDelta]:
        payload: dict[str, object] = {
            "model": self.config.model,
            "messages": messages,
            "stream": True,
        }
        if temperature is not None:
            payload["temperature"] = temperature
        request = Request(
            f"{self.config.base_url.rstrip('/')}/chat/completions",
            data=json.dumps(payload).encode(),
            headers={
                "Content-Type": "application/json",
                **(
                    {"Authorization": f"Bearer {self.config.api_key}"}
                    if self.config.api_key
                    else {}
                ),
            },
            method="POST",
        )
        try:
            response = await asyncio.to_thread(
                self._opener, request, timeout=self.config.timeout_seconds
            )
            try:
                for raw_line in response:
                    line = raw_line.decode("utf-8", errors="replace").rstrip("\r\n")
                    delta = _parse_sse_line(line)
                    if delta is not None:
                        yield delta
            finally:
                response.close()
        except HTTPError as exc:
            body = exc.read().decode(errors="replace")
            raise LLMHTTPError(exc.code, body) from exc
        except URLError as exc:
            raise LLMError(f"llm network error: {exc.reason}") from exc

    async def complete(self, messages: list[Mapping[str, object]]) -> str:
        parts: list[str] = []
        async for delta in self.stream_chat(messages):
            parts.append(delta.text)
        return "".join(parts)
