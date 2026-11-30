from app.game.models import GameState
def test_authored_world_has_eight_rooms_twelve_items_and_two_locked_exits(world):
    assert len(world["rooms"]) == 8
    assert len(world["items"]) == 12
    locked = [(room_id, direction) for room_id, room in world["rooms"].items() for direction in room.get("locked", {})]
    assert locked == [("gear_hall", "north"), ("wind_stair", "north")]
    assert world["shopkeeper"]["id"] == "ivo"


def test_room_restricted_item_cannot_be_used_early(engine, state):
    state.room_items["tide_gate"].remove("spark_case")
    state.inventory.append("spark_case")
    next_state, outcomes = engine.execute(state, [{"type": "use", "args": {"item": "spark_case"}}])
    assert outcomes[0]["valid"] is False
    assert outcomes[0]["reason"] == "item_wrong_location"
    assert "spark_case" in next_state.inventory
    assert not next_state.flags.get("beacon_lit", False)


def test_engine_preserves_all_declared_items_after_round_trip(engine, state):
    first, results = engine.execute(state, [{"type": "take", "args": {"item": "rope"}}])
    assert results[0]["valid"] is True
    second, results = engine.execute(first, [{"type": "drop", "args": {"item": "rope"}}])
    assert results[0]["valid"] is True
    engine.assert_invariants(second)


def test_shop_stock_and_inventory_remain_conserved_after_sale(engine, state):
    state.room = "keeper_kiosk"
    state.room_items["tide_gate"].remove("rope")
    state.inventory.append("rope")
    updated, results = engine.execute(state, [{"type": "trade", "args": {"npc": "ivo", "item": "rope", "mode": "sell"}}])
    assert results[0]["valid"] is True
    assert updated.shop_stock["rope"] == 1
    engine.assert_invariants(updated)


def test_look_can_examine_carried_items_and_locked_hatch(engine, state):
    state.room_items["tide_gate"].remove("rope")
    state.inventory.append("rope")
    carried, carried_result = engine.execute(state, [{"type": "look", "args": {"target": "rope"}}])
    assert carried_result[0]["valid"] is True
    _, hatch_result = engine.execute(carried, [{"type": "look", "args": {"target": "hatch"}}])
    assert hatch_result[0]["valid"] is True
