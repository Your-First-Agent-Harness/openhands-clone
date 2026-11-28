"""EventStore ABC and crash-tolerant JSONL implementation(D4)."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from collections.abc import Iterator
from pathlib import Path

from .model import Event
from .types import (
    CmdOutputObservation,
    CmdRunAction,
    FileEditAction,
    FileEditObservation,
    MessageAction,
    ThinkObservation,
)

_EVENT_TYPES: dict[str, type[Event]] = {
    cls.kind: cls
    for cls in (
        CmdRunAction,
        FileEditAction,
        MessageAction,
        CmdOutputObservation,
        FileEditObservation,
        ThinkObservation,
    )
}


def decode_event(raw: str) -> Event:
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("event JSON must contain an object")
    kind = value.get("kind")
    if not isinstance(kind, str):
        raise ValueError("event kind must be a string")
    event_type = _EVENT_TYPES.get(kind, Event)
    return event_type.from_dict(value)


class EventStoreError(RuntimeError):
    """Raised for invalid offsets or malformed persisted events."""


class EventStore(ABC):
    @abstractmethod
    def append(self, event: Event) -> int:
        """Persist one event and return its zero-based offset."""

    @abstractmethod
    def read(self, *, start: int = 0) -> Iterator[tuple[int, Event]]:
        """Replay events from an offset."""

    @abstractmethod
    def count(self) -> int:
        """Return the number of complete event records."""


class JsonlEventStore(EventStore):
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def append(self, event: Event) -> int:
        if not isinstance(event, Event):
            raise TypeError("event must be an Event")
        offset = self.count()
        with self.path.open("a", encoding="utf-8") as stream:
            stream.write(event.to_json() + "\n")
            stream.flush()
        return offset

    def read(self, *, start: int = 0) -> Iterator[tuple[int, Event]]:
        if start < 0:
            raise EventStoreError("start offset must be non-negative")
        if not self.path.exists():
            return
        with self.path.open(encoding="utf-8") as stream:
            for offset, raw in enumerate(stream):
                if not raw.strip():
                    continue
                if offset < start:
                    continue
                try:
                    yield offset, decode_event(raw)
                except ValueError as exc:
                    raise EventStoreError(f"invalid event at offset {offset}: {exc}") from exc

    def count(self) -> int:
        if not self.path.exists():
            return 0
        return sum(1 for line in self.path.open(encoding="utf-8") if line.strip())

    def recover_trailing_partial(self) -> bool:
        """Drop a final unterminated JSON fragment, simulating crash recovery."""
        if not self.path.exists():
            return False
        raw = self.path.read_bytes()
        if not raw or raw.endswith(b"\n"):
            return False
        last_newline = raw.rfind(b"\n")
        self.path.write_bytes(raw[: last_newline + 1])
        return True
