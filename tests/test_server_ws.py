from fastapi.testclient import TestClient

from harness_py.agent import CodeActAgent
from harness_py.events import CmdOutputObservation, CmdRunAction
from harness_py.server import create_app


class Model:
    async def next_action(self, task, history):
        return CmdRunAction.create("true") if len(history) == 1 else None


class Runtime:
    async def execute(self, action, context):
        return CmdOutputObservation.create("ok")


def test_websocket_replays_existing_events(tmp_path):
    app = create_app(agent_factory=lambda: CodeActAgent(Model(), Runtime()), state_dir=tmp_path)
    client = TestClient(app)
    session_id = client.post("/sessions").json()["id"]
    client.post(f"/sessions/{session_id}/runs", json={"task": "hello", "cwd": str(tmp_path)})
    with client.websocket_connect(f"/sessions/{session_id}/events/ws?start=0") as ws:
        first = ws.receive_json()
        assert first["offset"] == 0
        assert first["kind"] == "message"
        assert first["eventId"] == first["id"]


def test_websocket_unknown_session_closes_with_404(tmp_path):
    client = TestClient(create_app(state_dir=tmp_path))
    try:
        with client.websocket_connect("/sessions/nope/events/ws"):
            raise AssertionError("websocket should reject unknown session")
    except Exception as exc:
        assert "4404" in str(exc) or "WebSocketDisconnect" in type(exc).__name__
