"""CodeAct step loop with parser/model integration(D8/D12)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from harness_py.events import (
    Action,
    CmdRunAction,
    Event,
    FileEditAction,
    MessageAction,
    Observation,
)
from harness_py.parser import ParsedAction
from harness_py.runtime import Runtime, RuntimeContext


class AgentModel(Protocol):
    async def next_action(self, task: str, history: list[Event]) -> Action | None: ...


class TextAgentModel(Protocol):
    async def complete(self, messages: list[dict[str, object]]) -> str: ...


@dataclass(frozen=True, slots=True)
class AgentResult:
    history: tuple[Event, ...]
    iterations: int
    status: str


def action_from_parsed(parsed: ParsedAction) -> Action:
    if parsed.kind == "cmd_run":
        return CmdRunAction.create(str(parsed.payload.get("command", "")))
    if parsed.kind == "edit":
        return FileEditAction.create(
            str(parsed.payload.get("path", "")),
            str(parsed.payload.get("old", parsed.payload.get("oldText", ""))),
            str(parsed.payload.get("new", parsed.payload.get("newText", ""))),
        )
    return Action(payload=dict(parsed.payload))


class CodeActAgent:
    def __init__(self, model, runtime: Runtime, *, max_iterations: int = 20) -> None:
        if max_iterations < 1:
            raise ValueError("max_iterations must be positive")
        self.model = model
        self.runtime = runtime
        self.max_iterations = max_iterations

    async def run(self, task: str, context: RuntimeContext) -> AgentResult:
        history: list[Event] = [MessageAction.create(task)]
        for iteration in range(1, self.max_iterations + 1):
            action = await self._next_action(task, history)
            if action is None:
                return AgentResult(tuple(history), iteration - 1, "finished")
            history.append(action)
            try:
                observation = await self.runtime.execute(action, context)
            except Exception as exc:
                observation = Observation(source=action.source, payload={"error": str(exc)})
            history.append(observation)
        return AgentResult(tuple(history), self.max_iterations, "max-iterations")

    async def _next_action(self, task: str, history: list[Event]) -> Action | None:
        if hasattr(self.model, "next_action"):
            return await self.model.next_action(task, history)
        if not hasattr(self.model, "complete"):
            raise TypeError("model must provide next_action or complete")
        messages = [{"role": "user", "content": task}]
        if history:
            messages.append({"role": "system", "content": f"history events: {len(history)}"})
        text = await self.model.complete(messages)
        from harness_py.parser import parse_response

        actions = parse_response(text)
        return action_from_parsed(actions[0]) if actions else None
