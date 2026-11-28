"""Small CodeAct-style agent loop(D8)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from harness_py.events import Action, Event, MessageAction, Observation
from harness_py.runtime import Runtime, RuntimeContext


class AgentModel(Protocol):
    async def next_action(self, task: str, history: list[Event]) -> Action | None: ...


@dataclass(frozen=True, slots=True)
class AgentResult:
    history: tuple[Event, ...]
    iterations: int
    status: str


class CodeActAgent:
    def __init__(self, model: AgentModel, runtime: Runtime, *, max_iterations: int = 20) -> None:
        if max_iterations < 1:
            raise ValueError("max_iterations must be positive")
        self.model = model
        self.runtime = runtime
        self.max_iterations = max_iterations

    async def run(self, task: str, context: RuntimeContext) -> AgentResult:
        history: list[Event] = [MessageAction.create(task)]
        for iteration in range(1, self.max_iterations + 1):
            action = await self.model.next_action(task, history)
            if action is None:
                return AgentResult(tuple(history), iteration - 1, "finished")
            history.append(action)
            try:
                observation = await self.runtime.execute(action, context)
            except Exception as exc:  # runtime failure becomes model-visible observation
                observation = Observation(source=action.source, payload={"error": str(exc)})
            history.append(observation)
        return AgentResult(tuple(history), self.max_iterations, "max-iterations")
