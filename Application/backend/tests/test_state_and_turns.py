import pytest


def test_health_and_coins_invariants(engine, state):
    state.health = 11
    with pytest.raises(AssertionError):
        engine.assert_invariants(state)
    state.health = 10
    state.coins = -1
    with pytest.raises(AssertionError):
        engine.assert_invariants(state)


def test_multi_action_stops_at_first_failure(engine, state):
    updated, results = engine.execute(state, [
        {"type": "take", "args": {"item": "rope"}},
        {"type": "move", "args": {"direction": "north"}},
        {"type": "take", "args": {"item": "spark_case"}},
    ])
    assert len(results) == 2
    assert results[0]["valid"] is True
    assert results[1]["valid"] is False
    assert "rope" in updated.inventory
    assert "spark_case" in updated.room_items["tide_gate"]


def test_win_condition_requires_room_flag_and_core(engine, state):
    state.room = "beacon_crown"
    state.inventory.append("beacon_core")
    state.room_items["lens_chamber"].remove("beacon_core")
    state.flags["beacon_lit"] = True
    engine._update_terminal_status(state)
    assert state.status == "won"


def test_loss_at_zero_health(engine, state):
    state.health = 0
    engine._update_terminal_status(state)
    assert state.status == "lost"


def test_new_game_starting_at_zero_health_is_lost(world):
    from app.game.engine import RuleEngine

    custom_world = {**world, "start": {**world["start"], "health": 0}}
    state = RuleEngine(custom_world).new_state()
    assert state.health == 0
    assert state.status == "lost"


def test_zero_health_cannot_remain_in_playing_state(engine, state):
    state.health = 0
    with pytest.raises(AssertionError, match="zero health"):
        engine.assert_invariants(state)
