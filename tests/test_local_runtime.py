import asyncio
from pathlib import Path

import pytest

from harness_py.events import CmdRunAction, FileEditAction
from harness_py.runtime import LocalRuntime, RuntimeContext, UnsupportedActionError


def run(coro):
    return asyncio.run(coro)


def test_local_runtime_captures_stdout_stderr_and_exit_code(tmp_path: Path):
    observation = run(
        LocalRuntime().execute(
            CmdRunAction.create("printf out; printf err >&2; exit 3"),
            RuntimeContext(cwd=tmp_path),
        )
    )
    assert observation.output == "out"
    assert observation.exit_code == 3
    assert observation.payload["error"] == "err"


def test_local_runtime_uses_action_cwd(tmp_path: Path):
    observation = run(
        LocalRuntime().execute(CmdRunAction.create("pwd"), RuntimeContext(cwd=tmp_path))
    )
    assert Path(observation.output.strip()).resolve() == tmp_path.resolve()


def test_local_runtime_timeout_returns_observation(tmp_path: Path):
    observation = run(
        LocalRuntime().execute(
            CmdRunAction.create("sleep 1"), RuntimeContext(cwd=tmp_path, timeout_seconds=0.02)
        )
    )
    assert observation.exit_code == -1
    assert "timed out" in observation.payload["error"]


def test_local_runtime_rejects_unsupported_action(tmp_path: Path):
    with pytest.raises(UnsupportedActionError, match="does not support"):
        run(
            LocalRuntime().execute(
                FileEditAction.create("x", "a", "b"), RuntimeContext(cwd=tmp_path)
            )
        )
