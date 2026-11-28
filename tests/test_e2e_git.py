import subprocess

from fastapi.testclient import TestClient

from harness_py.agent import CodeActAgent
from harness_py.events import CmdOutputObservation, CmdRunAction
from harness_py.server import create_app


class Model:
    def __init__(self):
        self.calls = 0

    async def next_action(self, task, history):
        self.calls += 1
        return CmdRunAction.create("printf e2e") if self.calls == 1 else None


class Runtime:
    async def execute(self, action, context):
        return CmdOutputObservation.create("e2e")


def test_temporary_git_workspace_rest_ws_flow(tmp_path):
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    client = TestClient(
        create_app(agent_factory=lambda: CodeActAgent(Model(), Runtime()), state_dir=tmp_path)
    )
    session_id = client.post("/sessions").json()["id"]
    result = client.post(
        f"/sessions/{session_id}/runs", json={"task": "run e2e", "cwd": str(tmp_path)}
    )
    assert result.json()["status"] == "finished"
    events = client.get(f"/sessions/{session_id}/events").json()
    assert len(events) == 3
    with client.websocket_connect(f"/sessions/{session_id}/events/ws?start=1") as ws:
        assert ws.receive_json()["kind"] == "cmd_run"
