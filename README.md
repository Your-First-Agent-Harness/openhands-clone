# harness-py(OpenHands-clone)

学习标签目录 `OpenHands-clone`,对外代号 **harness-py**:用 Python(uv)从零净室实现的事件流 Agent 平台,对标 [`All-Hands-AI/OpenHands`](https://github.com/All-Hands-AI/OpenHands)(MIT)。

> 研究 pin 为 **`0.62.0`** —— Python 架构的最后一版。上游 1.x 已整体重写为 TypeScript/Electron;本项目学习经典的 Event/Action/Observation 事件流架构,故固定在该 tag。

## MVP 范围

Event/Action/Observation 模型 + jsonl EventStream + LocalRuntime + bash/edit 插件 + CodeAct 式 loop + FastAPI/WebSocket + CLI + microagent + 规则版 confirmation。

## 快速开始(Day 1 骨架)

```bash
uv sync
uv run pytest
uv run ruff check src
uv run harness-py hello
```

需要真实模型时使用根目录 `.env.example` 的 `HARNESS_*` 变量;默认测试全部离线 mock。

## 导航

- [30 天路线图](roadmap/roadmap-30d.md)
- [研究笔记 00 总览](docs/research/00-overview.md)
- [第三方署名](THIRD_PARTY_NOTICES.md) · [净室台账](docs/clean-room-log.md)
- 共用约定见仓库根 `shared/conventions.md`
