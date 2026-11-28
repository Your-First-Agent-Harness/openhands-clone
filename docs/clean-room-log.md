# 净室台账 - harness-py

规则见 shared/conventions.md §1。每个研究/实现批次登记一行。

| 批次 | 日期 | 阅读的上游 pin 路径 | 产出模块 | 是否复制代码 | AI 提示是否含上游源码 | 备注 |
|---|---|---|---|---|---|---|
| B0 | 2026-11-28 | 仅仓库树与 README([EMAIL]) | docs/research/00-overview.md | 否 | 否 | D0 结构核验,确认 0.62.0 为 Python 最后一版 |
| B1 | 2026-11-28 | Event envelope/source/codec 行为笔记,对应 OpenHands 0.62.0 events | src/harness_py/events/model.py、tests/test_event_model.py | 否 | 否 | Event 基类与 JSON codec 独立实现,Action/Observation 延至 D3 |
| B2 | 2026-11-28 | Action/Observation 配对与 CodeAct 裁剪类型行为笔记 | src/harness_py/events/types.py、tests/test_event_types.py | 否 | 否 | Event 子类+kind 判别、factory 与 source 语义独立设计 |
| B3 | 2026-11-28 | EventStore append/replay/offset 与 JSONL 崩溃尾部行为笔记 | src/harness_py/events/store.py、tests/test_event_store.py | 否 | 否 | kind 注册解码、offset 错误包装与 partial recovery 独立设计 |
| B4 | 2026-11-28 | EventStream replay/live 发布订阅与 asyncio queue 行为笔记 | src/harness_py/events/stream.py、tests/test_event_stream.py | 否 | 否 | 持久化优先、watermark 去重与 async iterator 独立设计 |
| B5 | 2026-11-28 | Runtime ABC、Context 与 action→observation port 行为笔记 | src/harness_py/runtime/base.py、tests/test_runtime_base.py | 否 | 否 | 可替换 runtime 生命周期与最小依赖边界独立设计 |
| B6 | 2026-11-28 | LocalRuntime shell/cwd/timeout 行为笔记 | src/harness_py/runtime/local.py、tests/test_local_runtime.py | 否 | 否 | asyncio subprocess、结构化 timeout observation 独立设计 |
| B7 | 2026-11-28 | CodeAct action→runtime→observation step loop 行为笔记 | src/harness_py/agent.py、tests/test_agent.py | 否 | 否 | AgentModel protocol、异常观测化与迭代预算独立设计 |
| B8 | 2026-11-28 | FileEdit editor plugin 唯一替换/失败观测行为笔记 | src/harness_py/runtime/editor.py、tests/test_editor_runtime.py | 否 | 否 | cwd 边界、unique match 与结构化失败观测独立设计 |
| B9 | 2026-11-28 | OpenAI-compatible chat completions SSE 与错误边界行为笔记 | src/harness_py/llm.py、tests/test_llm.py | 否 | 否 | urllib+asyncio.to_thread、SSE delta 与 opener 注入独立设计 |
| B10 | 2026-11-28 | CodeAct fenced shell/tool response parser 行为笔记 | src/harness_py/parser.py、tests/test_parser.py | 否 | 否 | ParsedAction、shell fence 与 JSON tool 标签独立设计 |
| B11 | 2026-11-28 | 文本模型+parser+runtime 多步 CodeAct loop 行为笔记 | src/harness_py/agent.py、tests/test_agent_parser_integration.py | 否 | 否 | capability check、首动作消费与迭代预算独立设计 |
| B12 | 2026-11-28 | AgentController INIT/RUNNING/AWAITING/FINISHED/ERROR 状态行为笔记 | src/harness_py/controller.py、tests/test_controller.py | 否 | 否 | snapshot、合法转移表与终态保护独立设计 |
| B13 | 2026-11-28 | headless application 全链路与 JSONL replay 行为笔记 | src/harness_py/application.py、tests/test_application.py | 否 | 否 | EventStream+Controller+Agent+Runtime 装配与 replay 独立设计 |
| B14 | 2026-11-28 | FastAPI session/run/events REST 路由行为笔记 | src/harness_py/server.py、tests/test_server.py | 否 | 否 | agent factory 注入、session lock 与 summary/replay API 独立设计 |
| B15 | 2026-11-28 | FastAPI WebSocket offset replay/live 事件推送行为笔记 | src/harness_py/server.py、tests/test_server_ws.py | 否 | 否 | 复用 EventStream async iterator、close code 与 server→client 协议独立设计 |
| B16 | 2026-11-28 | 静态 HTML 事件查看器与 WebSocket 浏览器接入行为笔记 | src/harness_py/frontend/index.html、tests/test_frontend.py | 否 | 否 | 无构建链 viewer、session 输入与事件追加显示独立设计 |
| B17 | 2026-11-28 | Markdown microagent trigger/prompt injection 行为笔记 | src/harness_py/microagent.py、tests/test_microagent.py | 否 | 否 | 文件名排序、大小写不敏感匹配与标签化注入独立设计 |
| B18 | 2026-11-28 | LocalRuntime dangerous command confirmation 行为笔记 | src/harness_py/runtime/local.py、tests/test_confirmation.py | 否 | 否 | fail-closed callback、最小危险 token 集与异常传播独立设计 |
| B19 | 2026-11-28 | Provider pre-stream retry 与 SSE side-effect 边界行为笔记 | src/harness_py/retry.py、tests/test_retry.py | 否 | 否 | 429/5xx/network 分类、指数退避与 started watermark 独立设计 |
| B20 | 2026-11-28 | headless run CLI、workspace cwd 与 JSONL event log 行为笔记 | src/harness_py/cli.py、tests/test_cli_run.py | 否 | 否 | argparse 子命令、provider wiring 与 secret-safe config 独立设计 |
| B21 | 2026-11-28 | workspace AGENTS/git/action docs system prompt 行为笔记 | src/harness_py/prompt.py、tests/test_prompt.py | 否 | 否 | 确定性 prompt、git 降级与不读取 credential 独立设计 |
| B22 | 2026-11-28 | timeout/malformed/confirmation/network 统一错误分类行为笔记 | src/harness_py/errors.py、tests/test_errors.py | 否 | 否 | NormalizedError、retryable 与 user_action 独立设计 |
| B23 | 2026-11-28 | configurable runtime plugin registry 行为笔记 | src/harness_py/runtime/registry.py、tests/test_registry.py | 否 | 否 | 显式 factory、名称规范化与 fail-fast duplicate 独立设计 |
| B24 | 2026-11-28 | WebSocket event ID、offset reconnect 与 bounded backpressure 行为笔记 | src/harness_py/events/stream.py、src/harness_py/server.py、tests/test_ws_hardening.py | 否 | 否 | Event.id envelope、offset replay 与 queue full fail-closed 独立设计 |
| B25 | 2026-11-28 | wheel 构建与 fresh venv 安装行为验证 | pyproject.toml、dist/harness_py-0.0.1-py3-none-any.whl | 否 | 否 | 仅验证本仓库构建产物与入口可安装运行 |
| B26 | 2026-11-28 | ADR、completion checklist、retrospective 文档定稿行为 | docs/ADR.md、docs/completion-checklist.md、docs/retrospective.md | 否 | 否 | 汇总自有实现决策与 MVP 边界 |
| B27 | 2026-11-28 | mypy typing hardening 与 pytest-cov coverage freeze 行为验证 | src/harness_py/events/store.py、llm.py、cli.py、runtime/local.py | 否 | 否 | protocol、环境映射与 callback 类型独立收紧 |
| B28 | 2026-11-28 | temporary git workspace REST/WS e2e 行为验证 | tests/test_e2e_git.py、evidence/d029-test.txt | 否 | 否 | mock agent/runtime、REST persistence 与 offset replay 独立组合 |
| B29 | 2026-11-28 | MVP release checklist 与最终构建/测试验收行为 | docs/release-checklist.md、evidence/d030-* | 否 | 否 | 汇总本仓库独立实现的 release evidence |
