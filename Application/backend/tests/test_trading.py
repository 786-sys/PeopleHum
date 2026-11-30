def _at_shop(state):
    state.room = "keeper_kiosk"
    state.room_items["tide_gate"].remove("rope")
    state.inventory.append("rope")
    return state


def test_buy_requires_stock_and_affordable_coins(engine, state):
    _at_shop(state)
    updated, results = engine.execute(state, [{"type": "trade", "args": {"npc": "ivo", "item": "iron_key", "mode": "buy"}}])
    assert results[0]["valid"] is True
    assert updated.coins == 4
    assert "iron_key" in updated.inventory
    assert updated.shop_stock["iron_key"] == 0


def test_buy_rejects_when_insufficient_funds(engine, state):
    state.room = "keeper_kiosk"
    state.coins = 3
    updated, results = engine.execute(state, [{"type": "trade", "args": {"npc": "ivo", "item": "iron_key", "mode": "buy"}}])
    assert results[0]["reason"] == "not_enough_coins"
    assert updated.coins == 3


def test_sell_pays_half_price_rounded_down(engine, state):
    state.room = "keeper_kiosk"
    state.shop_stock["iron_key"] = 0
    state.inventory.append("iron_key")
    state.coins = 0
    updated, results = engine.execute(state, [{"type": "trade", "args": {"npc": "ivo", "item": "iron_key", "mode": "sell"}}])
    assert results[0]["valid"] is True
    assert updated.coins == 2
    assert "iron_key" not in updated.inventory
    assert updated.shop_stock["iron_key"] == 1


def test_buyback_uses_item_configured_price_not_shop_retail_price(engine, state):
    state.room = "keeper_kiosk"
    state.shop_stock["health_tonic"] = 0
    state.inventory.append("health_tonic")
    state.coins = 0
    updated, results = engine.execute(state, [{"type": "trade", "args": {"npc": "ivo", "item": "health_tonic", "mode": "sell"}}])
    assert results[0]["valid"] is True
    # health_tonic item value is 4, despite its shop retail price being 2.
    assert updated.coins == 2


def test_reselling_catalogue_item_preserves_shop_retail_price(engine, state):
    state.room = "keeper_kiosk"
    state.shop_stock["health_tonic"] = 0
    state.inventory.append("health_tonic")
    state.coins = 0
    sold, outcomes = engine.execute(state, [{"type": "trade", "args": {"npc": "ivo", "item": "health_tonic", "mode": "sell"}}])
    assert outcomes[0]["valid"] is True
    assert sold.shop_prices["health_tonic"] == 2
    bought, outcomes = engine.execute(sold, [{"type": "trade", "args": {"npc": "ivo", "item": "health_tonic", "mode": "buy"}}])
    assert outcomes[0]["valid"] is True
    assert bought.coins == 0
