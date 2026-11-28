import pytest

from harness_py.parser import parse_response


def test_parser_extracts_shell_blocks():
    actions = parse_response("thinking\n```bash\nprintf hello\n```\n")
    assert actions == [type(actions[0])("cmd_run", {"command": "printf hello"})]


def test_parser_extracts_json_tool_calls():
    actions = parse_response('<tool name="edit">{"path":"a","old":"x","new":"y"}</tool>')
    assert actions[0].kind == "edit"
    assert actions[0].payload["path"] == "a"


def test_parser_rejects_invalid_tool_json():
    with pytest.raises(ValueError, match="not valid JSON"):
        parse_response('<tool name="bash">{oops</tool>')


def test_parser_ignores_unrecognized_fences():
    assert parse_response("```python\nprint(1)\n```") == []
