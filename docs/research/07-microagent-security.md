# 研究笔记 07 - Microagent 与安全审批

> 状态:D18 已完成 Markdown trigger microagent 注入;confirmation 安全门在 D19 实现。
> 填写规则见 shared/templates/research-note-template.md 与 shared/conventions.md(净室规则)。

## 元信息
- 上游仓库 / 许可 / pin: All-Hands-AI/OpenHands / MIT / 0.62.0
- 对应上游路径: `openhands/microagent/`, `openhands/security/`
- 阅读人 / 日期 / 净室批次号: AI-assisted / 2026-11-28 / B17

## 1. 模块地图
| 文件/目录 | 一句话职责 | 邻居模块 |
|---|---|---|
| `microagent.py` | Markdown trigger loader、匹配与 prompt 注入 | Agent/Controller |
| `controller.py` | Awaiting user input 状态边界 | D19 confirmation |

## 2. 关键抽象
- Microagent = name + trigger + instructions。
- loader 只读取 `*.md`,缺少 trigger 的文件跳过。
- injection 返回原任务加有标签的 instructions,多命中按文件名顺序。

## 3. 数据流
1. 从 workspace microagents 目录加载 Markdown。
2. 按 task 大小写不敏感匹配 trigger。
3. 将 instruction block 追加到 prompt。
4. AgentModel 读取增强任务。

## 4. 错误与边界
- 不存在目录返回空列表。
- 没有命中时完全返回原 task。
- D18 不执行 Markdown 中的代码,只作为提示文本。

## 5. 裁剪决策(对接本项目 MVP)
| 上游能力 | 保留/砍/替代 | 理由 | 替代设计 |
|---|---|---|---|

## 6. 阅读清单
- [x] Markdown trigger loader 与 prompt injection
- [x] dangerous command confirmation(D19)

## 7. 开放问题
- microagent 指令是否允许覆盖系统 prompt:D18 只追加为任务上下文,不改变系统边界。
- dangerous command 默认策略:D19 采用无 callback 即拒绝,由上层显式批准。
