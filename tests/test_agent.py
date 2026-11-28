import asyncio

from harness_py.agent import CodeActAgent
from harness_py.events import CmdOutputObservation, CmdRunAction
from harness_py.runtime import RuntimeContext


class FakeModel:
    def __init__(self):
        self.calls = 0

    async def next_action(self, task, history):
        self.calls += 1
        if self.calls == 1:
            return CmdRunAction.create("printf done")
        return None


class FakeRuntime:
    async def execute(self, action, context):
        return CmdOutputObservation.create("done")


def test_codeact_loop_pairs_action_and_observation(tmp_path):
    async def scenario():
        model = FakeModel()
        result = await CodeActAgent(model, FakeRuntime()).run(
            "finish task", RuntimeContext(tmp_path)
        )
        assert result.status == "finished"
        assert result.iterations == 1
        assert [event.kind for event in result.history] == ["message", "cmd_run", "cmd_output"]

    asyncio.run(scenario())


def test_codeact_loop_stops_at_iteration_budget(tmp_path):
    class EndlessModel:
        async def next_action(self, task, history):
            return CmdRunAction.create("true")

    async def scenario():
        result = await CodeActAgent(EndlessModel(), FakeRuntime(), max_iterations=2).run(
            "loop", RuntimeContext(tmp_path)
        )
        assert result.status == "max-iterations"
        assert result.iterations == 2
        assert len(result.history) == 5

    asyncio.run(scenario())
