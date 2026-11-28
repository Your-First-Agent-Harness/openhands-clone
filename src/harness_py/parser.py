"""CodeAct response parser(D11): fenced shell blocks and explicit tool calls."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ParsedAction:
    kind: str
    payload: dict[str, Any]


_BLOCK_RE = re.compile(r"```(?:bash|sh|shell)\s*\n(?P<body>.*?)```", re.IGNORECASE | re.DOTALL)
_TOOL_RE = re.compile(
    r"<tool\s+name=[\"'](?P<name>[\w.-]+)[\"']\s*>(?P<body>.*?)</tool>",
    re.DOTALL | re.IGNORECASE,
)


def parse_response(text: str) -> list[ParsedAction]:
    actions: list[ParsedAction] = []
    for match in _BLOCK_RE.finditer(text):
        command = match.group("body").strip()
        if command:
            actions.append(ParsedAction("cmd_run", {"command": command}))
    for match in _TOOL_RE.finditer(text):
        body = match.group("body").strip()
        try:
            payload = json.loads(body)
        except json.JSONDecodeError as exc:
            raise ValueError(f"tool {match.group('name')} arguments are not valid JSON") from exc
        if not isinstance(payload, dict):
            raise ValueError(f"tool {match.group('name')} arguments must be an object")
        actions.append(ParsedAction(match.group("name"), payload))
    return actions
