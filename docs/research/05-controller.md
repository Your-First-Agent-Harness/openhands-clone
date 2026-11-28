# 研究笔记 05 - AgentController 状态机

> 状态:D13 已完成 AgentController 生命周期状态机;服务化与 confirmation 在 D14-D19 扩展。
> 填写规则见 shared/templates/research-note-template.md 与 shared/conventions.md(净室规则)。

## 元信息
- 上游仓库 / 许可 / pin: All-Hands-AI/OpenHands / MIT / 0.62.0
- 对应上游路径: `openhands/controller/agent_controller.py`
- 阅读人 / 日期 / 净室批次号: AI-assisted / 2026-11-28 / B12

## 1. 模块地图
| 文件/目录 | 一句话职责 | 邻居模块 |
|---|---|---|
| `controller.py` | 状态、snapshot、run 与用户输入挂起恢复 | Server/WS |
| `agent.py` | CodeAct 执行结果 | Controller input |

## 2. 关键抽象
- ControllerState 明确 INIT、RUNNING、AWAITING_USER_INPUT、FINISHED、ERROR。
- ControllerSnapshot 将状态与结果/错误绑定,服务层无需读取内部 agent。
- 合法转移表集中于 `_transition`,非法转移抛出 InvalidTransitionError。

## 3. 数据流
1. INIT→RUNNING 开始 agent。
2. agent 返回则 RUNNING→FINISHED。
3. agent 抛异常则 RUNNING→ERROR 并保留错误文本。
4. confirmation 可将 RUNNING→AWAITING_USER_INPUT→RUNNING。

## 4. 错误与边界
- 终态不可重复运行或恢复。
- await/resume 只能在对应状态调用。
- controller 不猜测用户输入内容,只管理生命周期。

## 5. 裁剪决策(对接本项目 MVP)
| 上游能力 | 保留/砍/替代 | 理由 | 替代设计 |
|---|---|---|---|

## 6. 阅读清单
- [x] Controller 状态转移与 snapshot
- [ ] FastAPI/WS 服务装配(D14-D16)
- [ ] confirmation 联动(D19)

## 7. 开放问题
- 服务端是否为每个 session 独立 controller: D15 会话路由中采用一 session 一 controller。
