# harness-py 30 天开发路线图(对标 All-Hands-AI/OpenHands)

- 研究 pin:`All-Hands-AI/OpenHands@0.62.0`(MIT;Python 架构最后一版,1.x 已整体重写为 TypeScript,D0 已核验)
- 技术栈:Python 3.11+ / uv,FastAPI + 极简前端
- MVP 边界:Event/Action/Observation 事件模型 + jsonl EventStream + LocalRuntime + bash/edit 插件 + CodeAct 式 loop + FastAPI/WebSocket + CLI + microagent + 轻量 confirmation
- 周主题:W1 事件模型与存储 / W2 Runtime+CodeAct+Controller / W3 服务化 / W4 硬化打包 / D29-30 e2e

| Day | 当日目标 | 上游阅读点(pin 0.62.0) | 交付物 | 验收命令 |
|---|---|---|---|---|
| D1 | uv 骨架当天可跑 | `pyproject.toml`、`openhands/` 包布局 | pyproject、src/harness_py、events 包、冒烟测试 | `uv run pytest && uv run ruff check src` |
| D2 | Event 基类与 EventSource | `openhands/events/event.py` | dataclass + JSON codec | round-trip 测试绿 |
| D3 | Action/Observation 配对(裁剪集) | `openhands/events/action/`、`events/observation/` | CmdRun/CmdOutput、FileEdit、Message、Think | 每类型单测绿 |
| D4 | EventStore ABC + Jsonl 存储 | `openhands/events/stream/event_store.py` | 追加/按 offset 读 | jsonl 文件断言测试绿 |
| D5 | EventStream 发布订阅中枢 | `openhands/events/stream/event_stream.py` | asyncio bus + subscribe | 顺序投递测试绿 |
| D6 | 重放事件流重建 State | `openhands/events/stream/` 的 state 语义 | reduce() 状态机 | 重放等价性测试绿 |
| D7 | Runtime ABC 与插件接口 | `openhands/runtime/base/runtime.py` | ABC + fake runtime 契约测试 | 契约测试绿(周 checkpoint) |
| D8 | LocalRuntime:asyncio 子进程 bash | `runtime/impl/local/`、`runtime/plugins/bash` | CmdRun→CmdOutputObservation | 子进程集成测试绿 |
| D9 | editor 插件:view/str-replace edit | `runtime/plugins/editor` | FileEdit 动作与失败观测 | 含失败用例测试绿 |
| D10 | LLM 模块 + pydantic 配置 | `openhands/llm/llm.py`、`core/config.py` | OpenAI 兼容客户端、settings | mock 测试绿;LIVE pong 冒烟(gated) |
| D11 | CodeAct 响应解析器 | `openhands/agenthub/codeact_agent/` | fenced block/工具调用 parser | 解析样例集单测绿 |
| D12 | CodeAct step loop(思考→动作→观测回灌,max iter) | codeact_agent 的 step 实现 | agent loop | 脚本化 mock 多步测试绿 |
| D13 | AgentController 状态机 | `openhands/controller/agent_controller.py` | INIT/RUNNING/AWAITING/FINISHED/ERROR | 状态转移测试绿 |
| D14 | 无头全链路 + jsonl 落盘重放 | 重读笔记 01/02/04/05 | `harness-py run --task` | 端到端 mock 测试绿 |
| D15 | FastAPI 应用与 REST 路由 | `openhands/server/app.py`、`routes/` | 创建会话/发消息/读事件 | httpx TestClient 测试绿 |
| D16 | WebSocket 事件流推送 | `openhands/server/ws.py` | WS 实时事件 | WS 客户端序列断言测试绿 |
| D17 | 极简前端:静态 HTML + 事件查看器 | `frontend/`(仅参考组织方式) | public/index.html + viewer | 手动检查 + 路由测试绿 |
| D18 | microagent:markdown trigger 注入 | `openhands/microagent/` | 触发匹配 + prompt 注入 | 触发测试绿 |
| D19 | confirmation:危险命令挂起/批准恢复 | `openhands/security/` | AWAITING_USER_INPUT 联动 WS | rm 挂起→批准恢复测试绿 |
| D20 | condenser lite:旧观测摘要截断 | `openhands/memory/condenser/` | 上下文裁剪策略 | 阈值单测绿 |
| D21 | 会话工作区与 resume API | `openhands/storage/` | 每会话目录 + 重启恢复 | 重启后 resume 测试绿 |
| D22 | system prompt 装配(工作区/动作文档/git) | codeact prompt 构造 | prompt builder | 快照测试 |
| D23 | 故障处理:重试退避、超时、畸形动作回灌 | llm/runtime 错误路径 | 容错层 | 故障注入组绿 |
| D24 | 插件注册表重构(配置启用 bash/edit) | runtime/plugins 挂载方式 | registry | 配置加载插件测试绿 |
| D25 | WS 加固:断线重连、事件 ID/背压 | server 连接管理 | 序号与重放 | 断连重连测试绿 |
| D26 | 打包:wheel + 全新 venv 安装验证 | — | `uv build` 产物 | 新 venv install + hello 绿 |
| D27 | 文档与 ADR、研究笔记定稿 | 全部笔记 | 文档包 | 文档完整性清单全过 |
| D28 | 冻结:mypy 零告警、覆盖率 ≥80% | — | 测试补齐 | `uv run mypy src && pytest --cov` |
| D29 | 临时 git 仓库 e2e(经 WS 全链路) | shared/e2e/README.md | e2e 脚本 | 通用夹具验收全过(mock + LIVE 一次) |
| D30 | 复盘、tag v0.1.0、交接 P3 | — | retrospective、tag | tag + 清单签字 |

## 预定义裁剪清单(落后时按序砍)
1. D17 前端(保留 CLI/事件查看器)
2. D18 microagent、D20 condenser
3. Docker runtime(只保留 LocalRuntime)
4. D25 WS 重连背压(保留基础 WS)
