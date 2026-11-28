"""Headless end-to-end application wiring(D14)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from harness_py.agent import AgentResult, CodeActAgent
from harness_py.controller import AgentController
from harness_py.events import Event, EventStream, JsonlEventStore, MessageAction
from harness_py.runtime import RuntimeContext


@dataclass(frozen=True, slots=True)
class RunSummary:
    result: AgentResult
    event_count: int
    event_log: Path


class HeadlessApplication:
    def __init__(self, agent: CodeActAgent, event_log: str | Path) -> None:
        self.controller = AgentController(agent)
        self.stream = EventStream(JsonlEventStore(event_log))
        self.event_log = Path(event_log)

    async def run(self, task: str, cwd: str | Path) -> RunSummary:
        await self.stream.publish(MessageAction.create(task))
        result = await self.controller.run(task, RuntimeContext(Path(cwd)))
        for event in result.history[1:]:
            await self.stream.publish(event)
        return RunSummary(result, self.stream.store.count(), self.event_log)

    def replay(self) -> list[tuple[int, Event]]:
        return list(self.stream.store.read())
