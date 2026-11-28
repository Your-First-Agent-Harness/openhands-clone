import asyncio

import pytest

from harness_py.events import CmdRunAction
from harness_py.runtime import ConfirmationRequired, LocalRuntime, RuntimeContext


def test_dangerous_command_requires_confirmation(tmp_path):
    async def scenario():
        runtime = LocalRuntime()
        with pytest.raises(ConfirmationRequired):
            await runtime.execute(
                CmdRunAction.create("rm -rf ./build"), RuntimeContext(tmp_path)
            )

    asyncio.run(scenario())


def test_approved_dangerous_command_runs(tmp_path):
    async def approve(command):
        return command.startswith("rm -rf")

    async def scenario():
        runtime = LocalRuntime(confirm=approve)
        observation = await runtime.execute(
            CmdRunAction.create("rm -rf ./build"), RuntimeContext(tmp_path)
        )
        assert observation.exit_code == 0

    asyncio.run(scenario())
