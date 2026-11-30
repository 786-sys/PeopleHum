import asyncio

import pytest

from app.ai.llm_client import ModelUnavailable
from app.logging.turn_logger import TurnLogger
from app.services.turn_service import TurnService
from app.storage.database import StateStore


class FixedParser:
    async def parse(self, player_input, state, world):
        return ({"actions": [{"type": "take", "args": {"item": "rope"}}], "needs_clarification": False}, "fixed parser output")


class FailingNarrator:
    async def narrate(self, player_input, results, state, world):
        raise ModelUnavailable("simulated narrator timeout")


def test_narrator_failure_does_not_commit_candidate_state(world, tmp_path):
    store = StateStore(tmp_path / "state.db")
    logger = TurnLogger(tmp_path / "turns.jsonl")
    service = TurnService(world, store, logger)
    service.parser = FixedParser()
    service.narrator = FailingNarrator()
    service.new_game("transaction-test")

    with pytest.raises(ModelUnavailable):
        asyncio.run(service.play_turn("transaction-test", "take the rope"))

    persisted = store.load("transaction-test")
    assert persisted is not None
    assert persisted.inventory == []
    assert "rope" in persisted.room_items["tide_gate"]


class FailingParser:
    async def parse(self, player_input, state, world):
        raise ModelUnavailable("simulated parser timeout")


def test_parser_failure_is_logged_without_changing_state(world, tmp_path):
    store = StateStore(tmp_path / "state.db")
    log_path = tmp_path / "turns.jsonl"
    service = TurnService(world, store, TurnLogger(log_path))
    service.parser = FailingParser()
    service.new_game("parser-failure-test")

    with pytest.raises(ModelUnavailable):
        asyncio.run(service.play_turn("parser-failure-test", "take the rope"))

    persisted = store.load("parser-failure-test")
    assert persisted is not None
    assert persisted.inventory == []
    assert "rope" in persisted.room_items["tide_gate"]
    log = log_path.read_text(encoding="utf-8")
    assert "simulated parser timeout" in log
