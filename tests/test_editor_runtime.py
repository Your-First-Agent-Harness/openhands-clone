import asyncio

from harness_py.events import FileEditAction
from harness_py.runtime import EditorRuntime, RuntimeContext


def test_editor_replaces_unique_text(tmp_path):
    (tmp_path / "app.py").write_text("value = 1\n", encoding="utf-8")
    observation = asyncio.run(
        EditorRuntime().execute(
            FileEditAction.create("app.py", "value = 1", "value = 2"), RuntimeContext(tmp_path)
        )
    )
    assert observation.payload["success"] is True
    assert (tmp_path / "app.py").read_text(encoding="utf-8") == "value = 2\n"


def test_editor_rejects_missing_or_ambiguous_text(tmp_path):
    (tmp_path / "app.py").write_text("x\nx\n", encoding="utf-8")
    runtime = EditorRuntime()
    ambiguous = asyncio.run(
        runtime.execute(FileEditAction.create("app.py", "x", "y"), RuntimeContext(tmp_path))
    )
    missing = asyncio.run(
        runtime.execute(FileEditAction.create("missing.py", "x", "y"), RuntimeContext(tmp_path))
    )
    assert ambiguous.payload["success"] is False
    assert "matched 2" in ambiguous.payload["error"]
    assert missing.payload["error"] == "file not found"


def test_editor_rejects_path_escape(tmp_path):
    observation = asyncio.run(
        EditorRuntime().execute(
            FileEditAction.create("../secret", "a", "b"), RuntimeContext(tmp_path)
        )
    )
    assert observation.payload["success"] is False
    assert observation.payload["error"] == "path escapes cwd"
