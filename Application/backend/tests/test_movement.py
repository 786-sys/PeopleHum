def test_move_through_valid_exit(engine, state):
    updated, results = engine.execute(state, [{"type": "move", "args": {"direction": "east"}}])
    assert results[0]["valid"] is True
    assert updated.room == "map_gallery"


def test_reject_nonexistent_exit(engine, state):
    updated, results = engine.execute(state, [{"type": "move", "args": {"direction": "north"}}])
    assert results[0]["valid"] is False
    assert results[0]["reason"] == "no_exit"
    assert updated.room == "tide_gate"


def test_locked_exit_requires_key_and_use(engine, state):
    state.room = "gear_hall"
    updated, results = engine.execute(state, [{"type": "move", "args": {"direction": "north"}}])
    assert results[0]["reason"] == "locked_door"
    assert updated.room == "gear_hall"


def test_key_must_be_used_before_locked_exit(engine, state):
    state.room = "gear_hall"
    state.shop_stock["iron_key"] = 0
    state.inventory.append("iron_key")
    updated, results = engine.execute(state, [{"type": "move", "args": {"direction": "north"}}])
    assert results[0]["reason"] == "key_must_be_used"
    unlocked, use_results = engine.execute(state, [{"type": "use", "args": {"item": "iron_key", "target": "north"}}])
    assert use_results[0]["valid"] is True
    moved, move_results = engine.execute(unlocked, [{"type": "move", "args": {"direction": "north"}}])
    assert move_results[0]["valid"] is True
    assert moved.room == "wind_stair"


def test_key_cannot_unlock_a_different_direction(engine, state):
    state.room = "gear_hall"
    state.shop_stock["iron_key"] = 0
    state.inventory.append("iron_key")
    updated, results = engine.execute(state, [{"type": "use", "args": {"item": "iron_key", "target": "south door"}}])
    assert results[0]["valid"] is False
    assert results[0]["reason"] == "no_matching_locked_exit"
    assert "gear_hall:north" not in updated.unlocked_exits


def test_key_requires_clarification_if_multiple_exits_match(engine, state):
    engine.world["rooms"]["gear_hall"]["locked"]["west"] = "iron_key"
    state.room = "gear_hall"
    state.shop_stock["iron_key"] = 0
    state.inventory.append("iron_key")
    updated, results = engine.execute(state, [{"type": "use", "args": {"item": "iron_key"}}])
    assert results[0]["valid"] is False
    assert results[0]["reason"] == "ambiguous_locked_exit"
    assert updated.unlocked_exits == []
