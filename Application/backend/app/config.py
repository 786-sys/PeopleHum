from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[2]

try:
    from dotenv import load_dotenv
    load_dotenv(ROOT_DIR / ".env", override=False)
except ImportError:
    pass


def _as_bool(value: str | None, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _project_path(value: str | None, default: Path) -> Path:
    """Resolve configured paths from the project root, not the shell CWD.

    run.bat and Makefile start Uvicorn from the backend directory. Resolving
    relative .env values against ROOT_DIR keeps WORLD_PATH, DATABASE_PATH and
    TURN_LOG_PATH stable on Windows, macOS and Linux.
    """
    candidate = Path(value).expanduser() if value else default
    if not candidate.is_absolute():
        candidate = ROOT_DIR / candidate
    return candidate.resolve()


@dataclass(frozen=True)
class Settings:
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("APP_PORT", "8000"))
    database_path: Path = _project_path(os.getenv("DATABASE_PATH"), ROOT_DIR / "data" / "game.db")
    world_path: Path = _project_path(os.getenv("WORLD_PATH"), ROOT_DIR / "game" / "world.yaml")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1").rstrip("/")
    llm_model: str = os.getenv("LLM_MODEL", "qwen3:1.7b")
    llm_api_key: str = os.getenv("LLM_API_KEY", "none")
    llm_timeout_seconds: float = float(os.getenv("LLM_TIMEOUT_SECONDS", "9"))
    mock_llm: bool = _as_bool(os.getenv("MOCK_LLM"), True)
    log_path: Path = _project_path(os.getenv("TURN_LOG_PATH"), ROOT_DIR / "data" / "turns.jsonl")


settings = Settings()
