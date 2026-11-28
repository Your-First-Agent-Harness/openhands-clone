from fastapi.testclient import TestClient

from harness_py.server import create_app


def test_root_serves_static_event_viewer(tmp_path):
    response = TestClient(create_app(state_dir=tmp_path)).get("/")
    assert response.status_code == 200
    assert "harness-py event viewer" in response.text
    assert "WebSocket" in response.text
