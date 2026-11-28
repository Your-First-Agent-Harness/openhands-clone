# 研究笔记 03 - Runtime 抽象与沙箱后端

> 状态:D6-D9 已完成 Runtime ABC、LocalRuntime shell 与 EditorRuntime 文件替换插件;后续由 Controller 按 action kind 路由。
> 填写规则见 shared/templates/research-note-template.md 与 shared/conventions.md(净室规则)。

## 元信息
- 上游仓库 / 许可 / pin: All-Hands-AI/OpenHands / MIT / 0.62.0
- 对应上游路径: `openhands/runtime/base.py`, `runtime/impl/local/`
- 阅读人 / 日期 / 净室批次号: AI-assisted / 2026-11-28 / B5

## 1. 模块地图
| 文件/目录 | 一句话职责 | 邻居模块 |
|---|---|---|
| `runtime/base.py` | Runtime ABC、Context、生命周期 | LocalRuntime |
| `runtime/local.py` | CmdRunAction 本地 shell 执行 | EditorRuntime |
| `runtime/editor.py` | FileEditAction 唯一字符串替换 | Controller/plugin registry |
| `events/types.py` | Action/Observation 类型 | Runtime execute 端口 |

## 2. 关键抽象
- Runtime 是 Action→Observation 的异步端口,不暴露子进程/容器细节。
- RuntimeContext 携带 cwd 与 timeout,为 LocalRuntime 和未来容器 runtime 保持相同接口。
- `close()` 是生命周期边界,无资源后端也可安全调用。

## 3. 数据流
1. Controller 选择 runtime。
2. 传入 typed Action 与 RuntimeContext。
3. runtime 执行并返回 typed Observation。
4. EventStream 负责持久化/广播,Runtime 不直接写日志。

## 4. 错误与边界
- 无法实例化抽象 Runtime。
- runtime-specific 错误归到 RuntimeErrorBase 子类。
- timeout 是 context 约束,具体后端负责落实。

## 5. 裁剪决策(对接本项目 MVP)
| 上游能力 | 保留/砍/替代 | 理由 | 替代设计 |
|---|---|---|---|

## 6. 阅读清单
- [x] Runtime ABC 与 Context
- [x] LocalRuntime 子进程生命周期(D7-D8)
- [x] editor plugin(D9)

## 7. 开放问题
- LocalRuntime 直接返回 CmdOutputObservation;FileEdit 独立 plugin/runtime 分派,避免 shell runtime 承担文件语义。
