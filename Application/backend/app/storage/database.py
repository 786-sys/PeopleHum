from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from ..game.models import GameState


class StateStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS saved_games (
                    session_id TEXT PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    saved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )
            conn.commit()

    def save(self, session_id: str, state: GameState) -> None:
        payload = json.dumps(state.to_dict(), separators=(",", ":"))
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO sessions(session_id, state_json) VALUES(?, ?)
                   ON CONFLICT(session_id) DO UPDATE SET
                     state_json=excluded.state_json, updated_at=CURRENT_TIMESTAMP""",
                (session_id, payload),
            )
            conn.commit()

    def load(self, session_id: str) -> GameState | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT state_json FROM sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        if not row:
            return None
        return GameState.from_dict(json.loads(row["state_json"]))

    def exists(self, session_id: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
        return row is not None

    def save_snapshot(self, session_id: str, state: GameState) -> None:
        payload = json.dumps(state.to_dict(), separators=(",", ":"))
        with self._connect() as conn:
            conn.execute(
                """INSERT INTO saved_games(session_id, state_json) VALUES(?, ?)
                   ON CONFLICT(session_id) DO UPDATE SET
                     state_json=excluded.state_json, saved_at=CURRENT_TIMESTAMP""",
                (session_id, payload),
            )
            conn.commit()

    def load_snapshot(self, session_id: str) -> GameState | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT state_json FROM saved_games WHERE session_id = ?", (session_id,)
            ).fetchone()
        if not row:
            return None
        return GameState.from_dict(json.loads(row["state_json"]))

    def delete_snapshot(self, session_id: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM saved_games WHERE session_id = ?", (session_id,))
            conn.commit()
