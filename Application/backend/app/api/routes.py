from __future__ import annotations

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from ..ai.llm_client import ModelUnavailable
from ..services.turn_service import TurnService, UnknownSession


class SessionRequest(BaseModel):
    session_id: str = Field(min_length=1, max_length=128)


class TurnRequest(SessionRequest):
    input: str = Field(min_length=1, max_length=2000)


def build_router(service: TurnService) -> APIRouter:
    router = APIRouter()

    @router.get("/api/health")
    async def health():
        return {"ok": True}

    @router.post("/api/new")
    async def new_game(body: SessionRequest):
        state = service.new_game(body.session_id)
        return {"state": state.public_dict()}

    @router.post("/api/turn")
    async def turn(body: TurnRequest):
        try:
            return await service.play_turn(body.session_id, body.input)
        except UnknownSession:
            return JSONResponse(status_code=404, content={"error": "Unknown session_id"})
        except ModelUnavailable as exc:
            # No state has been committed if either required model call failed.
            return JSONResponse(status_code=503, content={"error": str(exc)})

    @router.get("/api/debug")
    async def get_debug(session_id: str):
        record = service.last_debug.get(session_id)
        if record is None:
            return JSONResponse(status_code=404, content={"error": "No debug record for this session"})
        return record

    @router.get("/api/state")
    async def get_state(session_id: str):
        state = service.store.load(session_id)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "Unknown session_id"})
        room = service.world["rooms"][state.room]
        return {
            **state.public_dict(),
            "room_name": room.get("name", state.room),
            "description": room.get("description", ""),
        }

    @router.post("/api/save")
    async def save(body: SessionRequest):
        state = service.store.load(body.session_id)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "Unknown session_id"})
        service.store.save_snapshot(body.session_id, state)
        return {"saved": True, "state": state.public_dict()}

    @router.post("/api/load")
    async def load(body: SessionRequest):
        # Prefer the last explicit save. If there is no snapshot yet, return
        # the automatically persisted current session so refresh/resume works.
        state = service.store.load_snapshot(body.session_id)
        if state is not None:
            service.store.save(body.session_id, state)
        else:
            state = service.store.load(body.session_id)
        if state is None:
            return JSONResponse(status_code=404, content={"error": "Unknown session_id"})
        return {"state": state.public_dict()}

    return router
