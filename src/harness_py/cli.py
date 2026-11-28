"""Command-line entry point for the headless agent application."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

from .agent import CodeActAgent
from .application import HeadlessApplication
from .llm import LLMConfig, OpenAICompatibleClient
from .runtime import LocalRuntime

BANNER = "harness-py v0.0.1 — clean-room event-stream agent"


@dataclass(frozen=True)
class ProviderConfig:
    base_url: str
    api_key: str
    model: str


def load_provider_config(env: dict[str, str] | None = None) -> ProviderConfig:
    values = os.environ if env is None else env
    return ProviderConfig(
        base_url=values.get("HARNESS_BASE_URL", "http://localhost:11434/v1"),
        api_key=values.get("HARNESS_API_KEY", ""),
        model=values.get("HARNESS_MODEL", "local-model"),
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="harness-py")
    subparsers = parser.add_subparsers(dest="command", required=False)
    subparsers.add_parser("hello")
    subparsers.add_parser("config")
    run = subparsers.add_parser("run")
    run.add_argument("task")
    run.add_argument("--cwd", default=".")
    run.add_argument("--events", default=".harness-py/events.jsonl")
    return parser


def _build_agent() -> CodeActAgent:
    config = load_provider_config()
    model = OpenAICompatibleClient(
        LLMConfig(config.base_url, config.api_key, config.model)
    )
    return CodeActAgent(model, LocalRuntime())


async def _run(task: str, cwd: str, events: str) -> int:
    summary = await HeadlessApplication(_build_agent(), Path(events)).run(task, cwd)
    print(json.dumps({"status": summary.result.status, "iterations": summary.result.iterations}))
    return 0


def main(argv: list[str] | None = None) -> int:
    raw_argv = sys.argv[1:] if argv is None else argv
    if raw_argv and raw_argv[0] not in {"hello", "config", "run"}:
        print(f"unknown command: {raw_argv[0]}", file=sys.stderr)
        return 1
    args = build_parser().parse_args(raw_argv)
    command = args.command or "hello"
    if command == "hello":
        print(f"{BANNER}\nhello from harness-py")
        return 0
    if command == "config":
        cfg = load_provider_config()
        print(
            json.dumps(
                {
                    "baseUrl": cfg.base_url,
                    "model": cfg.model,
                    "apiKeyConfigured": bool(cfg.api_key),
                },
                indent=2,
            )
        )
        return 0
    if command == "run":
        return asyncio.run(_run(args.task, args.cwd, args.events))
    return 1
