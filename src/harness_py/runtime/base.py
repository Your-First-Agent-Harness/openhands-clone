"""Runtime contract(D6): actions in, observations out."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

from harness_py.events import Action, Observation


class RuntimeErrorBase(RuntimeError):
    """Base error for runtime lifecycle and execution failures."""


@dataclass(frozen=True, slots=True)
class RuntimeContext:
    cwd: Path
    timeout_seconds: float = 30.0


class Runtime(ABC):
    """Minimal runtime port; concrete backends remain replaceable."""

    @abstractmethod
    async def execute(self, action: Action, context: RuntimeContext) -> Observation:
        """Execute one action and return one observation."""

    async def close(self) -> None:
        """Release backend resources; default runtime has none."""
        return None
