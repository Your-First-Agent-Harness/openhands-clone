import asyncio

import pytest

from harness_py.events import CmdRunAction, EventStream, JsonlEventStore


def test_bounded_stream_fails_closed_on_backpressure(tmp_path):
    async def scenario():
        stream = EventStream(JsonlEventStore(tmp_path / "events.jsonl"), queue_size=1)
        subscription = stream.subscribe()
        consumer = asyncio.create_task(anext(subscription))
        await asyncio.sleep(0)
        await stream.publish(CmdRunAction.create("one"))
        await consumer
        await stream.publish(CmdRunAction.create("two"))
        with pytest.raises(RuntimeError, match="backpressure"):
            await stream.publish(CmdRunAction.create("three"))
        await subscription.aclose()

    asyncio.run(scenario())
