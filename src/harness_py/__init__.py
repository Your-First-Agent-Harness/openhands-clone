"""harness-py: clean-room event-stream agent harness (Day 1 skeleton).

Modeled on the architecture of All-Hands-AI/OpenHands 0.62.0 (MIT),
independently implemented under the clean-room rules in shared/conventions.md.
"""

__version__ = "0.0.1"

from .agent import AgentResult, CodeActAgent
from .controller import AgentController, ControllerSnapshot, ControllerState, InvalidTransitionError

__all__ = [
    "AgentController",
    "AgentResult",
    "CodeActAgent",
    "ControllerSnapshot",
    "ControllerState",
    "InvalidTransitionError",
    "__version__",
]
