"""事件模型包(D2):Event 基类、来源枚举与 JSON codec。"""

from .model import Event, EventSource, utc_now
from .store import EventStore, EventStoreError, JsonlEventStore
from .stream import EventStream
from .types import (
    Action,
    CmdOutputObservation,
    CmdRunAction,
    FileEditAction,
    FileEditObservation,
    MessageAction,
    Observation,
    ThinkObservation,
)

__all__ = [
    "Action",
    "CmdOutputObservation",
    "CmdRunAction",
    "Event",
    "EventSource",
    "EventStore",
    "EventStoreError",
    "EventStream",
    "FileEditAction",
    "FileEditObservation",
    "MessageAction",
    "JsonlEventStore",
    "Observation",
    "ThinkObservation",
    "utc_now",
]
