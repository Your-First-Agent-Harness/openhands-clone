import asyncio

from harness_py.agent import CodeActAgent
from harness_py.application import HeadlessApplication
from harness_py.events import CmdOutputObservation, CmdRunAction


class Model:
    def __init__(self):
        self.calls = 0

    async def next_action(self, task, history):
        self.calls += 1
        return CmdRunAction.create("printf e2e") if self.calls == 1 else None


class Runtime:
    async def execute(self, action, context):
        return CmdOutputObservation.create("e2e")


def test_headless_application_persists_and_replays_full_history(tmp_path):
    async def scenario():
        app = HeadlessApplication(CodeActAgent(Model(), Runtime()), tmp_path / "events.jsonl")
        summary = await app.run("do it", tmp_path)
        assert summary.result.status == "finished"
        assert summary.event_count == 3
        replayed = app.replay()
        assert [event.kind for _, event in replayed] == ["message", "cmd_run", "cmd_output"]

    asyncio.run(scenario())
