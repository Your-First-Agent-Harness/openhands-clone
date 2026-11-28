# 研究笔记 02 - EventStream 与 EventStore

> 状态:D4-D5 已完成 EventStore JSONL 持久化与 EventStream asyncio 发布订阅。
> 填写规则见 shared/templates/research-note-template.md 与 shared/conventions.md(净室规则)。

## 元信息
- 上游仓库 / 许可 / pin: All-Hands-AI/OpenHands / MIT / 0.62.0
- 对应上游路径: `openhands/events/stream/event_store.py`, `event_stream.py`
- 阅读人 / 日期 / 净室批次号: AI-assisted / 2026-11-28 / B3

## 1. 模块地图
| 文件/目录 | 一句话职责 | 邻居模块 |
|---|---|---|
| `events/store.py` | EventStore ABC、JSONL append/replay、offset 与 partial recovery | EventStream(D5) |
| `events/model.py` | 事件 JSON codec | store 的持久化边界 |
| `events/stream.py` | 持久化优先、回放与 live queue 发布订阅 | Runtime/Controller |

## 2. 关键抽象
- `EventStore` 暴露 append/read/count,调用方不依赖文件格式。
- `JsonlEventStore` 用零基 offset 对应物理非空记录顺序,可从 offset 重放。
- 最后一条未完整落盘的记录可由 `recover_trailing_partial()` 截断恢复。

## 3. 数据流
1. Event 通过 `to_json()` 写入单行 JSONL。
2. append 返回当前 count 作为 offset。
3. read 从 start offset 读取并恢复为 Event。
4. 坏记录抛出带 offset 的 EventStoreError。

## 4. 错误与边界
- 负 offset 拒绝。
- 空文件/不存在文件按空流处理。
- 中间损坏记录不静默跳过;尾部 crash partial 提供显式恢复 API。

## 5. 裁剪决策(对接本项目 MVP)
| 上游能力 | 保留/砍/替代 | 理由 | 替代设计 |
|---|---|---|---|

## 6. 阅读清单
- [x] EventStore 抽象、append、offset replay
- [x] JSONL 崩溃尾部处理
- [x] EventStream async publish/subscribe(D5)

## 7. 开放问题
- D5 决策:只提供 async iterator,通过持久化优先与 offset watermark 保证回放到 live 切换不重复。
