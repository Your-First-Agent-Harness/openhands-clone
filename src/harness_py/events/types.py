"""Typed Action/Observation events for the MVP(D3)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, ClassVar

from .model import Event, EventSource


@dataclass(frozen=True, slots=True)
class Action(Event):
    """Agent intent that a runtime may execute."""

    kind: ClassVar[str] = "action"


@dataclass(frozen=True, slots=True)
class Observation(Event):
    """Environment result returned after an action."""

    kind: ClassVar[str] = "observation"


@dataclass(frozen=True, slots=True)
class CmdRunAction(Action):
    kind: ClassVar[str] = "cmd_run"

    @classmethod
    def create(cls, command: str, *, cwd: str | None = None) -> CmdRunAction:
        payload: dict[str, Any] = {"command": command}
        if cwd is not None:
            payload["cwd"] = cwd
        return cls(source=EventSource.AGENT, payload=payload)

    @property
    def command(self) -> str:
        return str(self.payload["command"])


@dataclass(frozen=True, slots=True)
class FileEditAction(Action):
    kind: ClassVar[str] = "file_edit"

    @classmethod
    def create(cls, path: str, old_text: str, new_text: str) -> FileEditAction:
        return cls(
            source=EventSource.AGENT,
            payload={"path": path, "oldText": old_text, "newText": new_text},
        )

    @property
    def path(self) -> str:
        return str(self.payload["path"])


@dataclass(frozen=True, slots=True)
class MessageAction(Action):
    kind: ClassVar[str] = "message"

    @classmethod
    def create(cls, text: str) -> MessageAction:
        return cls(source=EventSource.AGENT, payload={"text": text})

    @property
    def text(self) -> str:
        return str(self.payload["text"])


@dataclass(frozen=True, slots=True)
class CmdOutputObservation(Observation):
    kind: ClassVar[str] = "cmd_output"

    @classmethod
    def create(
        cls, output: str, *, exit_code: int = 0, error: str | None = None
    ) -> CmdOutputObservation:
        payload: dict[str, Any] = {"output": output, "exitCode": exit_code}
        if error is not None:
            payload["error"] = error
        return cls(source=EventSource.ENVIRONMENT, payload=payload)

    @property
    def output(self) -> str:
        return str(self.payload["output"])

    @property
    def exit_code(self) -> int:
        return int(self.payload["exitCode"])


@dataclass(frozen=True, slots=True)
class FileEditObservation(Observation):
    kind: ClassVar[str] = "file_edit_observation"

    @classmethod
    def create(cls, path: str, *, success: bool, error: str | None = None) -> FileEditObservation:
        payload: dict[str, Any] = {"path": path, "success": success}
        if error is not None:
            payload["error"] = error
        return cls(source=EventSource.ENVIRONMENT, payload=payload)


@dataclass(frozen=True, slots=True)
class ThinkObservation(Observation):
    kind: ClassVar[str] = "think"

    @classmethod
    def create(cls, text: str) -> ThinkObservation:
        return cls(source=EventSource.AGENT, payload={"text": text})


EventType = (
    CmdRunAction
    | FileEditAction
    | MessageAction
    | CmdOutputObservation
    | FileEditObservation
    | ThinkObservation
)
