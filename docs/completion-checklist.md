# MVP completion checklist

- [x] Event/Action/Observation typed model and JSON codec
- [x] JSONL persistence with offset replay and partial-tail recovery
- [x] Async EventStream with replay/live subscription and bounded queue
- [x] Local shell runtime and editor runtime
- [x] CodeAct parser and bounded step loop
- [x] OpenAI-compatible SSE client with pre-stream retry policy
- [x] AgentController lifecycle states
- [x] Headless application and CLI `run`
- [x] FastAPI REST routes and WebSocket event stream
- [x] Static event viewer
- [x] Markdown microagent trigger injection
- [x] Fail-closed dangerous command confirmation
- [x] Deterministic system prompt builder
- [x] Explicit runtime registry
- [x] Wheel build and clean-venv installation
- [x] Offline test suite and Ruff validation

## Intentionally out of scope

OAuth, SQL persistence, LSP, desktop UI, plugin marketplace, Docker runtime, multi-tenant isolation, and full model catalog remain post-MVP work.
