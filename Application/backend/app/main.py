from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .api.routes import build_router
from .config import settings
from .game.world_loader import WorldLoadError, load_world
from .logging.turn_logger import TurnLogger
from .services.turn_service import TurnService
from .storage.database import StateStore


app = FastAPI(title="AI Game Master", version="0.1.0")


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(status_code=400, content={"error": "Malformed request or missing required fields"})

try:
    world_data = load_world(settings.world_path)
    state_store = StateStore(settings.database_path)
    turn_logger = TurnLogger(settings.log_path)
    turn_service = TurnService(world_data, state_store, turn_logger)
    app.include_router(build_router(turn_service))
    startup_error = None
except WorldLoadError as exc:
    startup_error = str(exc)

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/")
async def index():
    if startup_error:
        return JSONResponse({"ok": False, "error": startup_error}, status_code=500)
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/api/startup-info")
async def startup_info():
    if startup_error:
        return JSONResponse({"ok": False, "error": startup_error}, status_code=500)
    return {"ok": True, "mock_llm": settings.mock_llm, "model": settings.llm_model}
