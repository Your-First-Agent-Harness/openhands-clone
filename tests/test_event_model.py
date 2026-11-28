"""D2 Event model and JSON codec tests."""

import json

import pytest

from harness_py.events import Event, EventSource


def test_event_defaults_are_serializable():
    event = Event(source=EventSource.USER, payload={"text": "hello"})
    data = event.to_dict()
    assert data["kind"] == "event"
    assert data["source"] == "user"
    assert data["payload"] == {"text": "hello"}
    assert data["id"]
    assert data["timestamp"].endswith("Z")


def test_event_json_round_trip_preserves_fields():
    original = Event(
        id="evt-1",
        source=EventSource.AGENT,
        timestamp="2026-01-01T00:00:00Z",
        payload={"step": 2, "ok": True},
    )
    restored = Event.from_json(original.to_json())
    assert restored == original
    assert json.loads(original.to_json())["kind"] == "event"


def test_missing_fields_and_wrong_types_are_rejected():
    with pytest.raises(ValueError, match="missing required"):
        Event.from_dict({"id": "x"})
    with pytest.raises(ValueError, match="payload must be an object"):
        Event.from_dict(
            {"id": "x", "kind": "event", "source": "user", "timestamp": "t", "payload": []}
        )
    with pytest.raises(ValueError, match="unknown event source"):
        Event.from_dict(
            {"id": "x", "kind": "event", "source": "robot", "timestamp": "t", "payload": {}}
        )


def test_invalid_json_is_reported():
    with pytest.raises(ValueError, match="invalid event JSON"):
        Event.from_json("not-json")
    with pytest.raises(ValueError, match="must contain an object"):
        Event.from_json("[]")
