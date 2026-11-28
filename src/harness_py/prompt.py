"""Deterministic system prompt assembly(D22)."""

from __future__ import annotations

import subprocess
from pathlib import Path

from .microagent import Microagent, inject_instructions


def _git_context(cwd: Path) -> str:
    try:
        branch = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "status", "--short"], cwd=cwd, capture_output=True, text=True, check=False
        ).stdout.strip()
    except OSError:
        return "git: unavailable"
    return f"git branch: {branch or '(detached)'}\ngit status:\n{status or '(clean)'}"


def build_system_prompt(cwd: str | Path, *, microagents: list[Microagent] | None = None) -> str:
    root = Path(cwd).resolve()
    rules_path = root / "AGENTS.md"
    rules = (
        rules_path.read_text(encoding="utf-8")
        if rules_path.exists()
        else "(no workspace rules)"
    )
    prompt = "\n\n".join(
        [
            "You are harness-py, a safe coding agent.",
            f"workspace: {root}",
            "workspace rules:\n" + rules,
            "available actions: run shell commands or edit files; explain failures.",
            _git_context(root),
        ]
    )
    if microagents:
        prompt = inject_instructions(prompt, microagents)
    return prompt
