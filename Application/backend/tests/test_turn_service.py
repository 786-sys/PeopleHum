import asyncio

import pytest

from app.ai.llm_client import ModelUnavailable
from app.game.engine import RuleEngine
from app.logging.turn_logger import TurnLogger
from app.services.turn_service import TurnService
from app.storage.database import StateStore


class FixedParser:
    def __init__(self, actions):
        self.actions = actions

    async def parse(self, player_input, state, world):
        return {
            "actions": self.actions,
            "needs_clarification": False,
            "clarification_question": "",
        }, '{"actions": []}'


class FailingNarrator:
    async def narrate(self, *args, **kwargs):
        raise ModelUnavailable("simulated narrator timeout")


def test_narrator_failure_does_not_commit_candidate_state(tmp_path, world):
    store = StateStore(tmp_path / "game.db")
    logger = TurnLogger(tmp_path / "turns.jsonl")
    service = TurnService(world, store, logger)
    initial = RuleEngine(world).new_state()
    store.save("transactional", initial)
    service.parser = FixedParser([{"type": "take", "args": {"item": "rope"}}])
    service.narrator = FailingNarrator()

    with pytest.raises(ModelUnavailable):
        asyncio.run(service.play_turn("transactional", "take the rope"))

    persisted = store.load("transactional")
    assert persisted is not None
    assert persisted.to_dict() == initial.to_dict()


def test_sessions_are_isolated(tmp_path, engine):
    store = StateStore(tmp_path / "game.db")
    first = engine.new_state()
    second = engine.new_state()
    first_after, _ = engine.execute(first, [{"type": "take", "args": {"item": "rope"}}])
    store.save("first", first_after)
    store.save("second", second)

    assert store.load("first").inventory == ["rope"]
    assert store.load("second").inventory == []


def test_ended_game_does_not_execute_more_actions(tmp_path, world):
    store = StateStore(tmp_path / "game.db")
    service = TurnService(world, store, TurnLogger(tmp_path / "turns.jsonl"))
    ended = RuleEngine(world).new_state()
    ended.status = "won"
    store.save("ended", ended)

    response = asyncio.run(service.play_turn("ended", "take the rope"))

    assert response["actions"] == []
    assert response["state"]["status"] == "won"
    assert store.load("ended").inventory == []
