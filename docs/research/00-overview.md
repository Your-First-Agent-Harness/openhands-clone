# 研究笔记 00 - 总览:All-Hands-AI/OpenHands

## 元信息
- 上游:`github.com/All-Hands-AI/OpenHands`,MIT,D0(2026-11-28)核验 star 94,470
- **研究 pin:`0.62.0`** —— Python 架构最后一版(含 `openhands/` 包与 `pyproject.toml`,D0 实测确认)
- 重要事实:1.x 系列(最新 v1.46.0)已整体重写为 TypeScript/Electron 架构,Python 包在新主线不存在;本项目学习经典事件流架构,故 pin 在 0.62.0
- 净室批次:B0(D0 结构核验)

## 1. 0.62.0 仓库地图(D0 实测)

| 路径 | 职责 | 关注度 |
|---|---|---|
| `openhands/events/` | Event 基类、action/ 与 observation/ 配对体系、stream/(EventStream、EventStore)、serialization | 高,W1 核心 |
| `openhands/controller/` | AgentController 状态机 | 高,D13 |
| `openhands/agenthub/codeact_agent/` | CodeActAgent 与响应解析 | 高,D11-12 |
| `openhands/runtime/` | base(Runtime ABC)、impl/(docker/e2b/local/remote)、plugins/(bash、editor、browser、jupyter、agent_skills) | 高,W2 |
| `openhands/llm/` | 基于 litellm 的 LLM 封装、重试、成本统计 | 高,D10 |
| `openhands/server/` | FastAPI app、routes、ws | 高,W3 |
| `openhands/microagent/` | markdown 触发式微代理 | 中,D18 |
| `openhands/security/` | 风险打分与 confirmation | 中,D19 |
| `openhands/memory/condenser/` | 历史压缩 | 中,D20 |
| `openhands/storage/` | 会话目录与 resume | 中,D21 |
| `openhands/core/config.py` | pydantic 配置体(LLMConfig/SandboxConfig/AppConfig) | 高,D10 |
| `frontend/` | React+Vite+TS 前端 | 低,只做极简替代 |
| `evaluation/` | SWE-bench 等评测 | 不研究 |

## 2. 关键抽象(待精读补签名)

- Event(基类,带 EventSource:USER/AGENT/ENV)→ Action 与 Observation 两大体系,成对出现(CmdRunAction ↔ CmdOutputObservation;FileEditAction;MessageAction;AgentDelegate/Finish…)
- EventStream:发布订阅中枢;EventStore ABC 有 File(jsonl)/Redis 等后端;**重放事件流即可重建 State**
- Runtime ABC:`run_action` + 文件读写;插件挂载工具能力;LocalRuntime 无隔离,Docker/E2B 为隔离后端
- AgentController:INIT/RUNNING/AWAITING_USER_INPUT/FINISHED/ERROR 状态机,`_step()` = agent.step 取 Action → runtime 执行 → Observation 回写流
- MicroAgent:`.openhands/microagents/*.md`,YAML frontmatter 的 triggers 命中后注入 prompt

## 3. MVP 裁剪(对接 harness-py)

保留:事件模型、jsonl store、LocalRuntime、bash/edit 插件、CodeAct loop、FastAPI+WS、CLI、microagent、规则版 confirmation、condenser lite。
砍:Docker/E2B runtime、browser/jupyter 插件、critic、resolver、企业集成、React 全套前端(静态 HTML 替代)、litellm(直接用 openai SDK 裸调)。

## 4. 阅读顺序(对应路线图)

D2-D6 events → D7-D9 runtime → D10 llm+config → D11-D12 codeact → D13 controller → D14 无头串联 → D15-D16 server/ws → D18-D20 microagent/security/condenser。

## 5. 开放问题
- 0.62.0 的 CodeAct 是否已全面转向 native tool calling(还是 fenced block 语法为主)?D11 读代码确认,parser 设计以此为准
- EventStore jsonl 的原子性与 fsync 策略(D4 实测)
