from fastapi.testclient import TestClient

from app.main import app


def test_health_contract():
    with TestClient(app) as client:
        response = client.get("/api/health")
        assert response.status_code == 200
        assert response.json() == {"ok": True}


def test_new_and_turn_contract():
    with TestClient(app) as client:
        created = client.post("/api/new", json={"session_id": "api-contract-test"})
        assert created.status_code == 200
        assert set(created.json()) == {"state"}
        assert created.json()["state"] == {
            "room": "tide_gate", "inventory": [], "health": 10, "coins": 8,
            "flags": {}, "status": "playing",
        }
        turn = client.post("/api/turn", json={"session_id": "api-contract-test", "input": "take the rope and go east"})
        assert turn.status_code == 200
        body = turn.json()
        assert set(body) == {"narration", "actions", "needs_clarification", "state"}
        assert [a["type"] for a in body["actions"]] == ["take", "move"]
        assert all(a["valid"] for a in body["actions"])
        assert body["state"]["room"] == "map_gallery"
        assert body["state"]["inventory"] == ["rope"]


def test_unknown_session_and_missing_field_errors():
    with TestClient(app) as client:
        missing = client.post("/api/turn", json={"session_id": "not-created", "input": "look"})
        assert missing.status_code == 404
        assert missing.json() == {"error": "Unknown session_id"}
        malformed = client.post("/api/new", json={})
        assert malformed.status_code == 400
        assert malformed.json() == {"error": "Malformed request or missing required fields"}


def test_save_and_load_restore_explicit_snapshot():
    with TestClient(app) as client:
        session_id = "api-save-load-test"
        client.post("/api/new", json={"session_id": session_id})
        client.post("/api/turn", json={"session_id": session_id, "input": "take the rope"})
        saved = client.post("/api/save", json={"session_id": session_id})
        assert saved.status_code == 200
        assert saved.json()["saved"] is True
        client.post("/api/turn", json={"session_id": session_id, "input": "drop the rope"})
        current = client.get(f"/api/state?session_id={session_id}").json()
        assert current["inventory"] == []
        restored = client.post("/api/load", json={"session_id": session_id})
        assert restored.status_code == 200
        assert restored.json()["state"]["inventory"] == ["rope"]


def test_save_and_load_endpoints_restore_explicit_snapshot():
    with TestClient(app) as client:
        session_id = "api-save-load-test"
        assert client.post("/api/new", json={"session_id": session_id}).status_code == 200
        client.post("/api/turn", json={"session_id": session_id, "input": "take the rope"})
        saved = client.post("/api/save", json={"session_id": session_id})
        assert saved.status_code == 200
        client.post("/api/turn", json={"session_id": session_id, "input": "go east"})
        restored = client.post("/api/load", json={"session_id": session_id})
        assert restored.status_code == 200
        assert restored.json()["state"]["room"] == "tide_gate"
        assert restored.json()["state"]["inventory"] == ["rope"]


def test_turn_after_win_does_not_mutate_state():
    from app.main import turn_service

    with TestClient(app) as client:
        session_id = "api-ended-game-test"
        client.post("/api/new", json={"session_id": session_id})
        # Drive the known valid route through the mock parser.
        commands = [
            "take the spark case", "go east", "go south", "buy the iron key",
            "go north", "go east", "use the iron key on north door", "go north",
            "take the brass key", "use the brass key on north door", "go north",
            "go east", "take the beacon core", "go north", "use the spark case",
        ]
        for command in commands:
            response = client.post("/api/turn", json={"session_id": session_id, "input": command})
            assert response.status_code == 200
        before = response.json()["state"]
        assert before["status"] == "won"
        after = client.post("/api/turn", json={"session_id": session_id, "input": "drop the beacon core"})
        assert after.status_code == 200
        assert after.json()["actions"] == []
        assert after.json()["state"] == before
