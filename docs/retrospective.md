# D001-D027 retrospective

## What worked

- One branch per day with no-ff merges kept each architectural increment auditable.
- Event-first design made REST, WebSocket, CLI and replay share one durable contract.
- Explicit dependency injection kept provider and runtime tests offline and deterministic.
- Clean-room notes recorded behavior and design decisions without copying upstream implementation.

## Trade-offs

- The MVP uses JSONL rather than SQL and a simple in-memory session registry.
- WebSocket reconnect is offset-based rather than a fully managed client protocol.
- Confirmation and microagent matching are intentionally conservative rule-based features.

## Follow-up

D028 will focus on type checking and coverage. D029 will validate a temporary repository through the service surface. D030 will package the release and record the handoff boundary.
