"""Event 基类与 JSON codec(D2)。

事件是 event-stream 的不可变记录:统一 id、时间、来源与 type,
具体 Action/Observation 在后续开发日扩展为独立 dataclass。
"""

from __future__ import annotations

import json
import uuid
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, ClassVar, Self


class EventSource(StrEnum):
    USER = "user"
    AGENT = "agent"
    ENVIRONMENT = "environment"
    SYSTEM = "system"


def utc_now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True, slots=True)
class Event:
    """可序列化的事件基类。

    ``kind`` 用于跨语言/跨进程判别,``payload`` 保留具体事件字段。
    codec 只接受 JSON-compatible 值,避免把 Python 对象隐式写进日志。
    """

    kind: ClassVar[str] = "event"
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source: EventSource = EventSource.SYSTEM
    timestamp: str = field(default_factory=utc_now)
    payload: Mapping[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "kind": self.kind,
            "source": self.source.value,
            "timestamp": self.timestamp,
            "payload": dict(self.payload),
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, separators=(",", ":"), sort_keys=True)

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> Self:
        required = ("id", "kind", "source", "timestamp", "payload")
        missing = [key for key in required if key not in data]
        if missing:
            raise ValueError(f"event missing required fields: {', '.join(missing)}")
        if data["kind"] != cls.kind:
            raise ValueError(f"expected event kind {cls.kind!r}, got {data['kind']!r}")
        if not isinstance(data["payload"], Mapping):
            raise ValueError("event payload must be an object")
        try:
            source = EventSource(data["source"])
        except ValueError as exc:
            raise ValueError(f"unknown event source: {data['source']!r}") from exc
        return cls(
            id=str(data["id"]),
            source=source,
            timestamp=str(data["timestamp"]),
            payload=dict(data["payload"]),
        )

    @classmethod
    def from_json(cls, raw: str) -> Self:
        try:
            value = json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(f"invalid event JSON: {exc.msg}") from exc
        if not isinstance(value, Mapping):
            raise ValueError("event JSON must contain an object")
        return cls.from_dict(value)
