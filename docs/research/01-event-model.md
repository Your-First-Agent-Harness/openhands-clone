# 研究笔记 01 - Event/Action/Observation 事件模型

> 状态:D2-D3 已完成 Event 基类、JSON codec 与裁剪 Action/Observation 类型。
> 填写规则见 shared/templates/research-note-template.md 与 shared/conventions.md(净室规则)。

## 元信息
- 上游仓库 / 许可 / pin:见本项目 THIRD_PARTY_NOTICES.md
- 对应上游路径(待逐条核验):

- 阅读人 / 日期 / 净室批次号:

## 元信息
- 上游仓库 / 许可 / pin: All-Hands-AI/OpenHands / MIT / 0.62.0
- 对应上游路径: `openhands/events/event.py`, `openhands/events/stream/`
- 阅读人 / 日期 / 净室批次号: AI-assisted / 2026-11-28 / B1

## 1. 模块地图
| 文件/目录 | 一句话职责 | 邻居模块 |
|---|---|---|
| `src/harness_py/events/model.py` | Event 元数据、来源枚举与 JSON codec | D3 Action/Observation |
| `src/harness_py/events/__init__.py` | 稳定公共导出 | EventStore/EventStream |

## 2. 关键抽象
- Event 是不可变 dataclass,字段为 id/kind/source/timestamp/payload。
- `EventSource` 区分 user、agent、environment、system,避免用自由字符串散落在调用方。
- JSON codec 明确要求对象 payload,未知 source、缺字段、坏 JSON 均抛 ValueError。

## 3. 数据流
1. 生产者创建 Event 或后续具体子类。
2. `to_json()` 生成稳定排序的单行 JSON,交给 D4 EventStore。
3. `from_json()` 校验 envelope 并恢复事件。

## 4. 错误与边界
- payload 只接受 Mapping;列表/标量拒绝。
- timestamp 当前保存 ISO-8601 字符串,不在 codec 层强行校验日期,便于重放旧日志。
- UUID 与当前时间默认生成,测试可以显式注入保证确定性。

## 5. 裁剪决策(对接本项目 MVP)
| 上游能力 | 保留/砍/替代 | 理由 | 替代设计 |
|---|---|---|---|
| Event 元数据与序列化 | 保留 | 是 EventStream 的稳定边界 | dataclass + JSONL |
| 完整 OpenHands 事件种类 | 分阶段 | D2 先锁 envelope,避免提前耦合 | D3 增加 Action/Observation |
| 多进程扩展字段 | 暂不实现 | MVP 先保证本地可读写 | payload 保留扩展空间 |

## 6. 阅读清单
- [x] 事件 envelope、source、序列化边界
- [x] Action/Observation 具体类型(D3)

## 7. 开放问题
- D3 决策:以 Event 子类表达 typed action/observation,通过 `kind` 保持 JSONL 可判别;后续 EventStore 可按 kind 注册解码器。
