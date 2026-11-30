from __future__ import annotations

import time
from typing import Any

from ..ai.llm_client import ModelUnavailable
from ..ai.narrator import Narrator
from ..ai.parser import ActionParser, ParseError
from ..game.engine import RuleEngine
from ..game.models import GameState
from ..logging.turn_logger import TurnLogger
from ..storage.database import StateStore


class UnknownSession(KeyError):
    pass


class TurnService:
    def __init__(self, world: dict[str, Any], store: StateStore, logger: TurnLogger):
        self.world = world
        self.engine = RuleEngine(world)
        self.store = store
        self.logger = logger
        self.parser = ActionParser()
        self.narrator = Narrator()
        self.last_debug: dict[str, dict[str, Any]] = {}

    def new_game(self, session_id: str) -> GameState:
        state = self.engine.new_state()
        self.store.delete_snapshot(session_id)
        self.store.save(session_id, state)
        self.last_debug.pop(session_id, None)
        return state

    async def play_turn(self, session_id: str, player_input: str) -> dict[str, Any]:
        started = time.perf_counter()
        state = self.store.load(session_id)
        if state is None:
            raise UnknownSession(session_id)
        if state.status != "playing":
            return {
                "narration": "This game has already ended. Start a new game to play again.",
                "actions": [],
                "needs_clarification": False,
                "state": state.public_dict(),
            }

        parser_started = time.perf_counter()
        raw_parser = ""
        try:
            parsed, raw_parser = await self.parser.parse(player_input, state.to_dict(), self.world)
        except ModelUnavailable as exc:
            parser_ms = round((time.perf_counter() - parser_started) * 1000, 2)
            debug_record = {
                "session_id": session_id,
                "input": player_input,
                "raw_parser_output": raw_parser,
                "parsed_actions": [],
                "validation_results": [],
                "model_error": str(exc),
                "parser_ms": parser_ms,
                "total_ms": round((time.perf_counter() - started) * 1000, 2),
            }
            self.last_debug[session_id] = debug_record
            self.logger.write(debug_record)
            raise
        except ParseError as exc:
            # A structurally invalid model response is safely rejected as a
            # clarification request; no game state has been changed.
            raw_parser = getattr(exc, "raw_output", "") or raw_parser
            question = "I couldn't reliably understand that. Could you try phrasing it another way?"
            debug_record = {
                "session_id": session_id, "input": player_input, "parser_error": str(exc),
                "raw_parser_output": raw_parser, "parsed_actions": [], "validation_results": [],
                "needs_clarification": True,
                "total_ms": round((time.perf_counter() - started) * 1000, 2),
            }
            self.last_debug[session_id] = debug_record
            self.logger.write(debug_record)
            return {"narration": question, "actions": [], "needs_clarification": True, "state": state.public_dict()}
        parser_ms = round((time.perf_counter() - parser_started) * 1000, 2)

        if parsed["needs_clarification"] or not parsed["actions"]:
            narration = parsed.get("clarification_question") or "What would you like to do?"
            debug_record = {
                "session_id": session_id, "input": player_input, "raw_parser_output": raw_parser,
                "parsed_actions": [], "validation_results": [], "needs_clarification": True,
                "parser_ms": parser_ms,
                "total_ms": round((time.perf_counter() - started) * 1000, 2),
            }
            self.last_debug[session_id] = debug_record
            self.logger.write(debug_record)
            return {"narration": narration, "actions": [], "needs_clarification": True, "state": state.public_dict()}

        engine_started = time.perf_counter()
        candidate_state, action_results = self.engine.execute(state, parsed["actions"])
        engine_ms = round((time.perf_counter() - engine_started) * 1000, 2)
        narrator_started = time.perf_counter()
        try:
            narration, raw_narrator = await self.narrator.narrate(
                player_input, action_results, candidate_state.to_dict(), self.world
            )
        except ModelUnavailable as exc:
            narrator_ms = round((time.perf_counter() - narrator_started) * 1000, 2)
            debug_record = {
                "session_id": session_id,
                "input": player_input,
                "raw_parser_output": raw_parser,
                "parsed_actions": parsed["actions"],
                "validation_results": action_results,
                "model_error": str(exc),
                "candidate_state_discarded": candidate_state.public_dict(),
                "parser_ms": parser_ms,
                "engine_ms": engine_ms,
                "narrator_ms": narrator_ms,
                "total_ms": round((time.perf_counter() - started) * 1000, 2),
            }
            self.last_debug[session_id] = debug_record
            self.logger.write(debug_record)
            raise
        narrator_ms = round((time.perf_counter() - narrator_started) * 1000, 2)

        # Commit only after both required model calls succeed. A parser or
        # narrator outage therefore cannot leave a half-applied turn behind.
        self.store.save(session_id, candidate_state)
        total_ms = round((time.perf_counter() - started) * 1000, 2)
        debug_record = {
            "session_id": session_id,
            "input": player_input,
            "raw_parser_output": raw_parser,
            "parsed_actions": parsed["actions"],
            "validation_results": action_results,
            "raw_narrator_output": raw_narrator,
            "state_after": candidate_state.public_dict(),
            "parser_ms": parser_ms,
            "engine_ms": engine_ms,
            "narrator_ms": narrator_ms,
            "total_ms": total_ms,
        }
        self.last_debug[session_id] = debug_record
        self.logger.write(debug_record)
        return {
            "narration": narration,
            "actions": action_results,
            "needs_clarification": False,
            "state": candidate_state.public_dict(),
        }
