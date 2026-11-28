import asyncio

import pytest

from harness_py.llm import ChatDelta, LLMHTTPError
from harness_py.retry import retry_stream


def test_retry_only_before_first_delta():
    calls = 0
    delays = []

    async def factory():
        nonlocal calls
        calls += 1
        if calls == 1:
            raise LLMHTTPError(503, "busy")
        yield ChatDelta("ok")

    async def scenario():
        return [
            delta
            async for delta in retry_stream(factory, sleep=lambda delay: _record(delays, delay))
        ]

    async def _record(target, value):
        target.append(value)

    assert [delta.text for delta in asyncio.run(scenario())] == ["ok"]
    assert calls == 2
    assert delays == [0.1]


def test_no_retry_after_stream_has_started():
    async def factory():
        yield ChatDelta("partial")
        raise LLMHTTPError(503, "late")

    async def scenario():
        return [delta async for delta in retry_stream(factory)]

    with pytest.raises(LLMHTTPError):
        asyncio.run(scenario())
