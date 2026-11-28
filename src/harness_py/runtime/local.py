"""Local asyncio subprocess runtime(D7)."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable, Callable
from pathlib import Path

from harness_py.events import CmdOutputObservation, CmdRunAction

from .base import Runtime, RuntimeContext, RuntimeErrorBase


class ConfirmationRequired(RuntimeErrorBase):
    """Raised when a command needs explicit user approval."""


class UnsupportedActionError(RuntimeErrorBase):
    pass


class LocalRuntime(Runtime):
    def __init__(
        self, *, confirm: Callable[[str], Awaitable[bool]] | None = None
    ) -> None:
        self.confirm = confirm

    def _requires_confirmation(self, command: str) -> bool:
        dangerous = ("rm -rf", "sudo ", "shutdown", "mkfs")
        return any(token in command.casefold() for token in dangerous)

    async def execute(self, action, context: RuntimeContext):
        if not isinstance(action, CmdRunAction):
            raise UnsupportedActionError(f"local runtime does not support {action.kind}")
        if self._requires_confirmation(action.command):
            if self.confirm is None or not await self.confirm(action.command):
                raise ConfirmationRequired(f"confirmation required for: {action.command}")
        cwd = Path(action.payload.get("cwd", context.cwd))
        if not cwd.is_absolute():
            cwd = context.cwd / cwd
        cwd = cwd.resolve()
        if not cwd.is_dir():
            return CmdOutputObservation.create(
                "", exit_code=1, error=f"cwd is not a directory: {cwd}"
            )
        try:
            process = await asyncio.create_subprocess_shell(
                action.command,
                cwd=cwd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(), timeout=context.timeout_seconds
                )
            except TimeoutError:
                process.kill()
                await process.communicate()
                return CmdOutputObservation.create(
                    "", exit_code=-1, error=f"command timed out after {context.timeout_seconds}s"
                )
        except OSError as exc:
            raise RuntimeErrorBase(f"failed to start command: {exc}") from exc

        output = stdout.decode(errors="replace")
        error = stderr.decode(errors="replace")
        return CmdOutputObservation.create(
            output,
            exit_code=process.returncode or 0,
            error=error or None,
        )
