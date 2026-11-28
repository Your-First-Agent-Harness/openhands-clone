from harness_py.events import (
    CmdOutputObservation,
    CmdRunAction,
    Event,
    FileEditAction,
    FileEditObservation,
    MessageAction,
    ThinkObservation,
)


def test_command_action_and_observation_are_distinct_events():
    action = CmdRunAction.create("printf hi", cwd="/tmp")
    observation = CmdOutputObservation.create("hi", exit_code=0)
    assert action.kind == "cmd_run"
    assert action.command == "printf hi"
    assert observation.kind == "cmd_output"
    assert observation.output == "hi"
    assert observation.exit_code == 0
    assert action.source.value == "agent"
    assert observation.source.value == "environment"


def test_file_edit_and_message_factories_keep_payload_shape():
    edit = FileEditAction.create("README.md", "old", "new")
    failed = FileEditObservation.create("README.md", success=False, error="not found")
    message = MessageAction.create("hello")
    thought = ThinkObservation.create("inspect first")
    assert edit.to_dict()["payload"] == {"path": "README.md", "oldText": "old", "newText": "new"}
    assert failed.to_dict()["payload"]["success"] is False
    assert message.text == "hello"
    assert thought.payload["text"] == "inspect first"


def test_subclass_round_trip_uses_its_kind():
    action = CmdRunAction.create("ls")
    restored = CmdRunAction.from_json(action.to_json())
    assert restored == action
    assert restored.kind == "cmd_run"
    try:
        Event.from_json(action.to_json())
    except ValueError as exc:
        assert "expected event kind" in str(exc)
    else:
        raise AssertionError("base Event must reject specialized kind")
