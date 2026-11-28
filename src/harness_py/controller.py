"""AgentController lifecycle state machine(D13)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from harness_py.agent import AgentResult, CodeActAgent
from harness_py.runtime import RuntimeContext


class ControllerState(StrEnum):
    INIT = "init"
    RUNNING = "running"
    AWAITING_USER_INPUT = "awaiting_user_input"
    FINISHED = "finished"
    ERROR = "error"


class InvalidTransitionError(RuntimeError):
    pass


@dataclass(frozen=True, slots=True)
class ControllerSnapshot:
    state: ControllerState
    result: AgentResult | None = None
    error: str | None = None


class AgentController:
    def __init__(self, agent: CodeActAgent) -> None:
        self.agent = agent
        self.snapshot = ControllerSnapshot(ControllerState.INIT)

    async def run(self, task: str, context: RuntimeContext) -> AgentResult:
        self._transition(ControllerState.RUNNING)
        try:
            result = await self.agent.run(task, context)
        except Exception as exc:
            self.snapshot = ControllerSnapshot(ControllerState.ERROR, error=str(exc))
            raise
        self.snapshot = ControllerSnapshot(ControllerState.FINISHED, result=result)
        return result

    def await_user_input(self) -> None:
        if self.snapshot.state is not ControllerState.RUNNING:
            raise InvalidTransitionError(f"cannot await input from {self.snapshot.state}")
        self._transition(ControllerState.AWAITING_USER_INPUT)

    def resume_after_input(self) -> None:
        if self.snapshot.state is not ControllerState.AWAITING_USER_INPUT:
            raise InvalidTransitionError(f"cannot resume from {self.snapshot.state}")
        self._transition(ControllerState.RUNNING)

    def _transition(self, state: ControllerState) -> None:
        allowed = {
            ControllerState.INIT: {ControllerState.RUNNING},
            ControllerState.RUNNING: {
                ControllerState.AWAITING_USER_INPUT,
                ControllerState.FINISHED,
                ControllerState.ERROR,
            },
            ControllerState.AWAITING_USER_INPUT: {ControllerState.RUNNING},
            ControllerState.FINISHED: set(),
            ControllerState.ERROR: set(),
        }
        if state not in allowed[self.snapshot.state]:
            raise InvalidTransitionError(f"invalid transition {self.snapshot.state} -> {state}")
        self.snapshot = ControllerSnapshot(state)
