import asyncio

import pytest

from harness_py.events import CmdRunAction, EventStream, JsonlEventStore


def test_publish_persists_and_delivers_in_order(tmp_path):
    async def scenario():
        stream = EventStream(JsonlEventStore(tmp_path / "events.jsonl"))
        received = []

        async def consume():
            async for item in stream.subscribe():
                received.append(item)
                if len(received) == 2:
                    break

        task = asyncio.create_task(consume())
        await asyncio.sleep(0)
        first = await stream.publish(CmdRunAction.create("one"))
        second = await stream.publish(CmdRunAction.create("two"))
        await asyncio.wait_for(task, timeout=1)
        assert [offset for offset, _ in received] == [first, second] == [0, 1]
        assert stream.subscriber_count == 0

    asyncio.run(scenario())


def test_subscriber_replays_then_receives_live_events(tmp_path):
    async def scenario():
        store = JsonlEventStore(tmp_path / "events.jsonl")
        stream = EventStream(store)
        await stream.publish(CmdRunAction.create("old"))
        received = []

        async def consume():
            async for item in stream.subscribe(start=0):
                received.append(item)
                if len(received) == 2:
                    break

        task = asyncio.create_task(consume())
        await asyncio.sleep(0)
        await stream.publish(CmdRunAction.create("new"))
        await asyncio.wait_for(task, timeout=1)
        assert [event.command for _, event in received] == ["old", "new"]

    asyncio.run(scenario())


def test_close_rejects_new_subscriptions_and_publish(tmp_path):
    async def scenario():
        stream = EventStream(JsonlEventStore(tmp_path / "events.jsonl"))
        stream.close()
        with pytest.raises(RuntimeError, match="closed"):
            await stream.publish(CmdRunAction.create("x"))
        with pytest.raises(RuntimeError, match="closed"):
            await anext(stream.subscribe())

    asyncio.run(scenario())
