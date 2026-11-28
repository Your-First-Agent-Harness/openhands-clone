"""Retry policy for pre-stream provider failures(D20)."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable

from .llm import ChatDelta, LLMError, LLMHTTPError


async def retry_stream(
    factory: Callable[[], AsyncIterator[ChatDelta]],
    *,
    attempts: int = 3,
    base_delay: float = 0.1,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> AsyncIterator[ChatDelta]:
    if attempts < 1:
        raise ValueError("attempts must be positive")
    for attempt in range(attempts):
        started = False
        try:
            async for delta in factory():
                started = True
                yield delta
            return
        except (LLMHTTPError, LLMError) as exc:
            retryable = isinstance(exc, LLMError) and not isinstance(exc, LLMHTTPError)
            if isinstance(exc, LLMHTTPError):
                retryable = exc.status == 429 or exc.status >= 500
            if started or not retryable or attempt == attempts - 1:
                raise
            await sleep(base_delay * (2**attempt))
