from fastapi.testclient import TestClient

from harness_py.agent import CodeActAgent
from harness_py.events import CmdOutputObservation, CmdRunAction
from harness_py.server import create_app


class Model:
    def __init__(self):
        self.calls = 0

    async def next_action(self, task, history):
        self.calls += 1
        return CmdRunAction.create("true") if self.calls == 1 else None


class Runtime:
    async def execute(self, action, context):
        return CmdOutputObservation.create("ok")


def test_rest_session_run_and_event_replay(tmp_path):
    client = TestClient(
        create_app(agent_factory=lambda: CodeActAgent(Model(), Runtime()), state_dir=tmp_path)
    )
    created = client.post("/sessions")
    assert created.status_code == 200
    session_id = created.json()["id"]
    result = client.post(
        f"/sessions/{session_id}/runs", json={"task": "hello", "cwd": str(tmp_path)}
    )
    assert result.status_code == 200
    assert result.json()["status"] == "finished"
    events = client.get(f"/sessions/{session_id}/events")
    assert events.status_code == 200
    assert [event["kind"] for event in events.json()] == ["message", "cmd_run", "cmd_output"]


def test_unknown_session_is_404(tmp_path):
    client = TestClient(create_app(state_dir=tmp_path))
    assert client.post("/sessions/nope/runs", json={"task": "x"}).status_code == 404
    assert client.get("/sessions/nope/events").status_code == 404
