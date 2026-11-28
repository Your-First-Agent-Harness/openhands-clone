import asyncio

import pytest

from harness_py import AgentController, ControllerState, InvalidTransitionError
from harness_py.agent import CodeActAgent
from harness_py.events import CmdOutputObservation
from harness_py.runtime import RuntimeContext


class Model:
    async def next_action(self, task, history):
        return None


class Runtime:
    async def execute(self, action, context):
        return CmdOutputObservation.create("ok")


def test_controller_reaches_finished_state(tmp_path):
    async def scenario():
        controller = AgentController(CodeActAgent(Model(), Runtime()))
        result = await controller.run("task", RuntimeContext(tmp_path))
        assert result.status == "finished"
        assert controller.snapshot.state is ControllerState.FINISHED

    asyncio.run(scenario())


def test_controller_await_and_resume_transitions(tmp_path):
    controller = AgentController(CodeActAgent(Model(), Runtime()))
    controller.snapshot = controller.snapshot.__class__(ControllerState.RUNNING)
    controller.await_user_input()
    assert controller.snapshot.state is ControllerState.AWAITING_USER_INPUT
    controller.resume_after_input()
    assert controller.snapshot.state is ControllerState.RUNNING
    with pytest.raises(InvalidTransitionError):
        controller.resume_after_input()
