"""FastAPI REST surface for headless sessions(D15)."""

from __future__ import annotations

import asyncio
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import BaseModel

from .agent import CodeActAgent
from .application import HeadlessApplication


class RunRequest(BaseModel):
    task: str
    cwd: str | None = None


@dataclass(slots=True)
class Session:
    app: HeadlessApplication
    lock: asyncio.Lock


def create_app(
    *,
    agent_factory: Callable[[], CodeActAgent] | None = None,
    state_dir: str | Path | None = None,
) -> FastAPI:
    root = Path(state_dir) if state_dir else Path(tempfile.mkdtemp(prefix="harness-py-api-"))
    sessions: dict[str, Session] = {}
    app = FastAPI(title="harness-py")

    @app.get("/", include_in_schema=False)
    async def viewer() -> FileResponse:
        return FileResponse(Path(__file__).parent / "frontend" / "index.html")

    @app.post("/sessions")
    async def create_session() -> dict[str, str]:
        session_id = f"session-{len(sessions) + 1}"
        if agent_factory is None:
            raise HTTPException(503, "no agent factory configured")
        event_log = root / session_id / "events.jsonl"
        sessions[session_id] = Session(
            HeadlessApplication(agent_factory(), event_log), asyncio.Lock()
        )
        return {"id": session_id}

    @app.post("/sessions/{session_id}/runs")
    async def run_session(session_id: str, request: RunRequest) -> dict[str, Any]:
        session = sessions.get(session_id)
        if session is None:
            raise HTTPException(404, "session not found")
        async with session.lock:
            summary = await session.app.run(request.task, request.cwd or str(root))
        return {
            "status": summary.result.status,
            "iterations": summary.result.iterations,
            "eventCount": summary.event_count,
            "finalState": session.app.controller.snapshot.state,
        }

    @app.get("/sessions/{session_id}/events")
    async def list_events(session_id: str) -> list[dict[str, Any]]:
        session = sessions.get(session_id)
        if session is None:
            raise HTTPException(404, "session not found")
        return [{"offset": offset, **event.to_dict()} for offset, event in session.app.replay()]

    @app.websocket("/sessions/{session_id}/events/ws")
    async def event_socket(websocket: WebSocket, session_id: str, start: int = 0) -> None:
        session = sessions.get(session_id)
        if session is None:
            await websocket.close(code=4404, reason="session not found")
            return
        if start < 0:
            await websocket.close(code=4400, reason="start must be non-negative")
            return
        await websocket.accept()
        try:
            async for offset, event in session.app.stream.subscribe(start=start):
                await websocket.send_json(
                    {"eventId": event.id, "offset": offset, **event.to_dict()}
                )
        except WebSocketDisconnect:
            return
        except RuntimeError:
            await websocket.close(code=1011, reason="event stream closed")

    return app
