"""Markdown-triggered microagent prompt injection(D18)."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class Microagent:
    name: str
    trigger: str
    instructions: str


def load_microagents(directory: str | Path) -> list[Microagent]:
    root = Path(directory)
    if not root.exists():
        return []
    agents: list[Microagent] = []
    for path in sorted(root.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        trigger_match = re.search(r"^trigger:\s*(.+)$", text, re.MULTILINE)
        if not trigger_match:
            continue
        body = text.split("\n---\n", 1)[-1].strip()
        agents.append(Microagent(path.stem, trigger_match.group(1).strip(), body))
    return agents


def matching_microagents(task: str, agents: list[Microagent]) -> list[Microagent]:
    lowered = task.casefold()
    return [agent for agent in agents if agent.trigger.casefold() in lowered]


def inject_instructions(task: str, agents: list[Microagent]) -> str:
    matches = matching_microagents(task, agents)
    if not matches:
        return task
    additions = "\n\n".join(
        f"[{agent.name} instructions]\n{agent.instructions}" for agent in matches
    )
    return f"{task}\n\n{additions}"
