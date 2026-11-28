# v0.1.0 release checklist

- [x] D001-D030 daily branches retained and pushed
- [x] Main contains no-ff merge commits for every daily increment
- [x] Offline deterministic test suite passes: 59 passed
- [x] Ruff passes
- [x] Mypy passes on 22 source files
- [x] Coverage gate passed at D028: 92% total
- [x] Wheel and sdist build successfully
- [x] Fresh venv install and CLI hello passed at D026
- [x] REST/WS temporary git e2e passed at D029
- [x] Clean-room ledger through B28
- [x] MVP boundaries documented

## Release boundary

This is a learning-oriented MVP, not a production OpenHands replacement. OAuth, SQL, LSP, desktop UI, plugin marketplace, Docker runtime, and multi-tenant isolation remain post-MVP.
