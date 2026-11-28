"""Async EventStream publish/subscribe bus(D5)."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from dataclasses import dataclass

from .model import Event
from .store import EventStore


@dataclass(slots=True)
class _Subscriber:
    queue: asyncio.Queue[tuple[int, Event]]


class EventStream:
    """Persist events first, then fan them out to live subscribers.

    Subscribers register before replay, so events published during replay are not
    lost. The offset watermark removes duplicates between the replay snapshot
    and the live queue.
    """

    def __init__(self, store: EventStore, *, queue_size: int = 0) -> None:
        if queue_size < 0:
            raise ValueError("queue_size must be non-negative")
        self.store = store
        self.queue_size = queue_size
        self._subscribers: set[int] = set()
        self._subscriber_data: dict[int, _Subscriber] = {}
        self._next_subscriber_id = 0
        self._closed = False

    async def publish(self, event: Event) -> int:
        if self._closed:
            raise RuntimeError("event stream is closed")
        offset = self.store.append(event)
        for subscriber in tuple(self._subscriber_data.values()):
            try:
                subscriber.queue.put_nowait((offset, event))
            except asyncio.QueueFull as exc:
                raise RuntimeError("event subscriber backpressure limit reached") from exc
        return offset

    async def subscribe(self, *, start: int = 0) -> AsyncIterator[tuple[int, Event]]:
        if self._closed:
            raise RuntimeError("event stream is closed")
        if start < 0:
            raise ValueError("start offset must be non-negative")

        self._next_subscriber_id += 1
        subscriber_id = self._next_subscriber_id
        subscriber = _Subscriber(asyncio.Queue(maxsize=self.queue_size))
        self._subscribers.add(subscriber_id)
        self._subscriber_data[subscriber_id] = subscriber
        watermark = start - 1
        try:
            for offset, event in self.store.read(start=start):
                watermark = offset
                yield offset, event
            while True:
                offset, event = await subscriber.queue.get()
                if offset <= watermark:
                    continue
                watermark = offset
                yield offset, event
        finally:
            self._subscribers.discard(subscriber_id)
            self._subscriber_data.pop(subscriber_id, None)

    def close(self) -> None:
        self._closed = True
        self._subscriber_data.clear()
        self._subscribers.clear()

    @property
    def subscriber_count(self) -> int:
        return len(self._subscriber_data)
