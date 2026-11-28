# Architecture Decision Records

## ADR-001: Event-first persistence

所有用户任务、agent action、runtime observation 先写入 JSONL `EventStore`,再广播到 `EventStream`。这样服务重启后可以按 offset replay,WebSocket 客户端也能用最后确认 offset 恢复。

## ADR-002: Replaceable runtime and model ports

`Runtime` 与 `AgentModel` 是最小 async protocol。LocalRuntime、EditorRuntime、OpenAI-compatible client 作为可替换实现,测试用 fake 实现,默认不依赖网络。

## ADR-003: Fail closed for dangerous commands

危险 shell token 在没有显式 async confirmation callback 时拒绝执行。服务层可以把拒绝转换为用户输入状态,但不能隐式批准。

## ADR-004: Retry only before streaming side effects

429、部分 5xx 与 network error 只在首个 SSE delta 之前重试。流已开始后直接传播异常,避免透明 replay 造成重复输出或副作用。

## ADR-005: Explicit plugin registration

RuntimeRegistry 只接受显式 factory,不从配置动态 import 任意路径。名称规范化并对重复注册 fail fast,以降低插件配置的执行风险。

## ADR-006: Lightweight service surface

FastAPI 提供 session/run/events REST、offset WebSocket 与无构建静态 viewer。OAuth、SQL、多租户、桌面 UI、完整插件市场不属于 MVP。
