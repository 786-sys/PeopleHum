def test_take_item_from_current_room(engine, state):
    updated, results = engine.execute(state, [{"type": "take", "args": {"item": "rope"}}])
    assert results[0]["valid"] is True
    assert "rope" in updated.inventory
    assert "rope" not in updated.room_items["tide_gate"]


def test_cannot_take_item_not_in_room(engine, state):
    updated, results = engine.execute(state, [{"type": "take", "args": {"item": "brass_key"}}])
    assert results[0]["valid"] is False
    assert results[0]["reason"] == "item_not_here"


def test_inventory_limit_is_five(engine, state):
    state.inventory = ["tide_map", "brass_compass", "oil_flask", "cracked_lens", "mirror_disc"]
    state.room_items["map_gallery"].remove("tide_map")
    state.room_items["map_gallery"].remove("brass_compass")
    state.room_items["tide_gate"].remove("oil_flask")
    state.room_items["signal_loft"].remove("cracked_lens")
    state.room_items["signal_loft"].remove("mirror_disc")
    updated, results = engine.execute(state, [{"type": "take", "args": {"item": "rope"}}])
    assert results[0]["reason"] == "inventory_full"
    assert len(updated.inventory) == 5


def test_drop_returns_item_to_room(engine, state):
    state.room_items["tide_gate"].remove("rope")
    state.inventory.append("rope")
    updated, results = engine.execute(state, [{"type": "drop", "args": {"item": "rope"}}])
    assert results[0]["valid"] is True
    assert "rope" not in updated.inventory
    assert "rope" in updated.room_items["tide_gate"]


def test_consumable_item_is_restricted_to_beacon_crown(engine, state):
    state.room_items["tide_gate"].remove("spark_case")
    state.inventory.append("spark_case")
    updated, results = engine.execute(state, [{"type": "use", "args": {"item": "spark_case"}}])
    assert results[0]["valid"] is False
    assert results[0]["reason"] == "item_wrong_location"
    assert "spark_case" in updated.inventory
    assert not updated.flags.get("beacon_lit", False)
