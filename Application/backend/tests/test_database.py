from app.storage.database import StateStore


def test_state_persists_between_store_instances(tmp_path, engine):
    path = tmp_path / "state.db"
    first = StateStore(path)
    state = engine.new_state()
    state.inventory.append("rope")
    state.room_items["tide_gate"].remove("rope")
    first.save("session-1", state)
    second = StateStore(path)
    loaded = second.load("session-1")
    assert loaded is not None
    assert loaded.inventory == ["rope"]
    assert loaded.room == "tide_gate"


def test_explicit_save_snapshot_can_restore_previous_state(tmp_path, engine):
    store = StateStore(tmp_path / "state.db")
    initial = engine.new_state()
    store.save("session-2", initial)
    store.save_snapshot("session-2", initial)

    progressed, _ = engine.execute(initial, [{"type": "take", "args": {"item": "rope"}}])
    store.save("session-2", progressed)
    assert store.load("session-2").inventory == ["rope"]

    restored = store.load_snapshot("session-2")
    assert restored is not None
    assert restored.inventory == []
    assert "rope" in restored.room_items["tide_gate"]


def test_new_game_can_clear_saved_snapshot(tmp_path, engine):
    store = StateStore(tmp_path / "state.db")
    state = engine.new_state()
    store.save_snapshot("session-3", state)
    store.delete_snapshot("session-3")
    assert store.load_snapshot("session-3") is None
