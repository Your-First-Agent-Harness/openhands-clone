"""Safe string-replacement editor plugin(D9)."""

from __future__ import annotations

from harness_py.events import FileEditAction, FileEditObservation

from .base import Runtime, RuntimeContext


class EditorRuntime(Runtime):
    async def execute(self, action, context: RuntimeContext):
        if not isinstance(action, FileEditAction):
            raise TypeError(f"editor runtime does not support {action.kind}")
        target = (context.cwd / action.path).resolve()
        if context.cwd.resolve() not in target.parents and target != context.cwd.resolve():
            return FileEditObservation.create(action.path, success=False, error="path escapes cwd")
        try:
            original = target.read_text(encoding="utf-8")
        except FileNotFoundError:
            return FileEditObservation.create(action.path, success=False, error="file not found")
        old_text = str(action.payload["oldText"])
        new_text = str(action.payload["newText"])
        count = original.count(old_text)
        if count != 1:
            reason = "not found" if count == 0 else f"matched {count} places"
            return FileEditObservation.create(action.path, success=False, error=reason)
        target.write_text(original.replace(old_text, new_text, 1), encoding="utf-8")
        return FileEditObservation.create(action.path, success=True)
