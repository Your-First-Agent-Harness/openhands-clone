import asyncio
from pathlib import Path

import pytest

from harness_py.events import CmdOutputObservation, CmdRunAction
from harness_py.runtime import Runtime, RuntimeContext


class FakeRuntime(Runtime):
    async def execute(self, action, context):
        assert context.cwd == Path("/tmp/project")
        return CmdOutputObservation.create(f"ran:{action.command}")


def test_runtime_contract_maps_action_to_observation():
    async def scenario():
        runtime = FakeRuntime()
        observation = await runtime.execute(
            CmdRunAction.create("pwd"), RuntimeContext(cwd=Path("/tmp/project"))
        )
        assert observation.output == "ran:pwd"
        await runtime.close()

    asyncio.run(scenario())


def test_runtime_is_abstract():
    with pytest.raises(TypeError):
        Runtime()
