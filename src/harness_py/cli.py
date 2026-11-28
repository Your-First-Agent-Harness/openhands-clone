"""最小 CLI 入口(Day 1 骨架)。

D14 起这里会接无头 agent 全链路;当前只提供 hello / config 两个子命令。
"""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass

BANNER = "harness-py v0.0.1 — clean-room event-stream agent (Day 1 skeleton)"


@dataclass(frozen=True)
class ProviderConfig:
    base_url: str
    api_key: str
    model: str


def load_provider_config(env: dict[str, str] | None = None) -> ProviderConfig:
    """统一读取 HARNESS_* 环境变量;无 key 时回退本地占位,保证离线可开发。"""
    env = os.environ if env is None else env
    return ProviderConfig(
        base_url=env.get("HARNESS_BASE_URL", "http://localhost:11434/v1"),
        api_key=env.get("HARNESS_API_KEY", ""),
        model=env.get("HARNESS_MODEL", "local-model"),
    )


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    command = argv[0] if argv else "hello"

    if command == "hello":
        print(f"{BANNER}\nhello from harness-py")
        return 0

    if command == "config":
        cfg = load_provider_config()
        # 脱敏:只报告 key 是否存在,与 trace 脱敏规则一致
        print(
            json.dumps(
                {
                    "baseUrl": cfg.base_url,
                    "model": cfg.model,
                    "apiKeyConfigured": cfg.api_key != "",
                },
                indent=2,
            )
        )
        return 0

    print(f"unknown command: {command}", file=sys.stderr)
    print("available: hello | config", file=sys.stderr)
    return 1
