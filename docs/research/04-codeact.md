# 研究笔记 04 - CodeActAgent 与 step loop

> 状态:D8-D12 已完成 CodeAct loop、SSE client、response parser 与文本模型接入;Controller 在 D13 扩展。
> 填写规则见 shared/templates/research-note-template.md 与 shared/conventions.md(净室规则)。

## 元信息
- 上游仓库 / 许可 / pin: All-Hands-AI/OpenHands / MIT / 0.62.0
- 对应上游路径: `openhands/agenthub/codeact_agent/`, `agent_controller.py`
- 阅读人 / 日期 / 净室批次号: AI-assisted / 2026-11-28 / B7

## 1. 模块地图
| 文件/目录 | 一句话职责 | 邻居模块 |
|---|---|---|
| `agent.py` | AgentModel protocol、CodeActAgent step loop | Runtime/EventStream |
| `runtime/base.py` | action execution port | LocalRuntime |
| `llm.py` | chat completions SSE delta client | parser/agent |
| `events/types.py` | typed action/observation history | Agent context |

## 2. 关键抽象
- `AgentModel.next_action(task, history)` 是可注入模型边界,测试不依赖网络。
- CodeActAgent 每轮追加 action 与 observation,保持完整可重放历史。
- None action 表示 finished,max_iterations 防止模型失控。

## 3. 数据流
1. 初始 MessageAction 保存任务。
2. model 根据历史产生 Action。
3. Runtime 执行动作,返回 Observation。
4. 下一轮 model 读取 action/observation,直到 None 或预算耗尽。

## 4. 错误与边界
- runtime 异常转换为 agent-visible Observation.error。
- max_iterations 必须为正整数。
- D8 不解析 fenced code 或 tool JSON,由 D10-D11 parser 层负责。

## 5. 裁剪决策(对接本项目 MVP)
| 上游能力 | 保留/砍/替代 | 理由 | 替代设计 |
|---|---|---|---|

## 6. 阅读清单
- [x] 最小 step loop 与 action/observation 回灌
- [x] LLM response parser(D11)
- [x] parser 接入文本模型多步 loop(D12)
- [x] OpenAI-compatible SSE client(D10)
- [ ] Controller 状态机(D13)

## 7. 开放问题
- parser 返回有序 ParsedAction 列表;D12 每轮只消费第一个 action,将动作数量纳入 max_iterations 预算。
