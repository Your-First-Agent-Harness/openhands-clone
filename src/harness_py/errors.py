"""Structured error normalization for provider/runtime boundaries(D23)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class NormalizedError:
    category: str
    message: str
    retryable: bool = False
    user_action: str | None = None


def normalize_error(error: BaseException) -> NormalizedError:
    name = type(error).__name__.casefold()
    message = str(error)
    if "timeout" in name or "timed out" in message.casefold():
        return NormalizedError("timeout", message, retryable=True, user_action="retry")
    if "json" in name or "invalid" in message.casefold():
        return NormalizedError("malformed-response", message, user_action="inspect model output")
    if "confirmation" in name:
        return NormalizedError(
            "confirmation-required", message, user_action="approve or revise command"
        )
    if "network" in name or "url" in name:
        return NormalizedError("network", message, retryable=True, user_action="retry")
    return NormalizedError("runtime", message)
