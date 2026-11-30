from __future__ import annotations

import json
import math
import os
import statistics
import sys
import time
from pathlib import Path

import httpx
import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = os.getenv("EVAL_BASE_URL", "http://127.0.0.1:8000")


def post(client: httpx.Client, endpoint: str, payload: dict):
    response = client.post(f"{BASE_URL}{endpoint}", json=payload)
    response.raise_for_status()
    return response.json()


def action_signature(items):
    return [{"type": x.get("type"), "args": x.get("args", {})} for x in items]


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    index = max(0, min(len(ordered) - 1, math.ceil(p * len(ordered)) - 1))
    return round(ordered[index], 3)


def rule_violation(state: dict, world: dict) -> bool:
    """Check every invariant visible through the public API state."""
    try:
        health = int(state.get("health", -1))
        coins = int(state.get("coins", -1))
        inventory = state.get("inventory", [])
        status = state.get("status")
        room = state.get("room")
        flags = state.get("flags", {})
        if not isinstance(inventory, list) or not isinstance(flags, dict):
            return True
        if not 0 <= health <= 10 or coins < 0 or len(inventory) > 5:
            return True
        if status not in {"playing", "won", "lost"} or room not in world["rooms"]:
            return True
        if len(inventory) != len(set(inventory)) or any(item not in world["items"] for item in inventory):
            return True
        if (health == 0) != (status == "lost"):
            return True

        win = world.get("win", {})
        requirements = win.get("requires", {}) or {}
        won = room == win.get("room")
        for key, expected in requirements.items():
            if key == "flag":
                won = won and bool(flags.get(str(expected), False))
            elif key == "flags" and isinstance(expected, dict):
                won = won and all(flags.get(k) == v for k, v in expected.items())
            elif key == "item":
                won = won and str(expected) in inventory
            elif key == "items" and isinstance(expected, list):
                won = won and all(str(item) in inventory for item in expected)
            else:
                won = won and flags.get(str(key)) == expected
        return (status == "won") != bool(won) if health > 0 else status != "lost"
    except (AttributeError, TypeError, ValueError):
        return True


def main() -> int:
    request_timeout = float(os.getenv("EVAL_REQUEST_TIMEOUT_SECONDS", "180"))
    client = httpx.Client(timeout=request_timeout)
    health = client.get(f"{BASE_URL}/api/health")
    health.raise_for_status()
    if health.json() != {"ok": True}:
        raise RuntimeError("/api/health did not return the required contract")
    startup = client.get(f"{BASE_URL}/api/startup-info").json()
    if os.getenv("REQUIRE_REAL_MODEL", "0").strip() == "1" and startup.get("mock_llm") is True:
        print("REQUIRE_REAL_MODEL=1, but the server reports MOCK_LLM=1; refusing to label this as a real-model evaluation.", file=sys.stderr)
        return 3
    world = yaml.safe_load((ROOT / "game" / "world.yaml").read_text(encoding="utf-8"))

    case_results = []
    action_matches = 0
    action_total = 0
    state_matches = 0
    state_total = 0
    violations = 0
    rejection_counts: dict[str, int] = {}
    latencies: list[float] = []

    sample_file = ROOT / "eval" / "sample_sessions.jsonl"
    for line in sample_file.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        session = json.loads(line)
        session_id = session.get("session_id", f"eval-{len(case_results)}")
        post(client, "/api/new", {"session_id": session_id})
        for turn_index, turn in enumerate(session.get("turns", []), start=1):
            started = time.perf_counter()
            got = post(client, "/api/turn", {"session_id": session_id, "input": turn["input"]})
            latency = time.perf_counter() - started
            latencies.append(latency)
            turn_actions = got.get("actions", [])
            got_actions = action_signature(turn_actions)
            for action in turn_actions:
                if not action.get("valid", False):
                    reason = str(action.get("reason") or "unspecified")
                    rejection_counts[reason] = rejection_counts.get(reason, 0) + 1
            expected_actions = turn.get("expected_actions")
            action_ok = expected_actions is None or got_actions == expected_actions
            if expected_actions is not None:
                action_total += 1
                action_matches += int(action_ok)
            expected_state = turn.get("expected_state")
            state_ok = None
            if expected_state is not None:
                state_ok = all(got.get("state", {}).get(k) == v for k, v in expected_state.items())
                state_total += 1
                state_matches += int(state_ok)
            violated = rule_violation(got.get("state", {}), world)
            violations += int(violated)
            case_results.append({
                "session": session_id, "turn": turn_index, "input": turn["input"],
                "expected_actions": expected_actions, "got_actions": got_actions,
                "action_match": action_ok, "expected_state": expected_state,
                "got_state": got.get("state"), "state_match": state_ok,
                "rejection_reasons": [str(a.get("reason")) for a in turn_actions if not a.get("valid", False)],
                "rule_violation": violated, "latency_s": round(latency, 3),
            })

    # Replay the supplied walkthrough independently and record whether it wins.
    walk_id = "eval-walkthrough"
    post(client, "/api/new", {"session_id": walk_id})
    walk = ROOT / "eval" / "walkthrough.txt"
    walk_steps = [x.strip() for x in walk.read_text(encoding="utf-8").splitlines() if x.strip() and not x.lstrip().startswith("#")]
    walk_state = None
    for command in walk_steps:
        started = time.perf_counter()
        response = post(client, "/api/turn", {"session_id": walk_id, "input": command})
        latencies.append(time.perf_counter() - started)
        walk_state = response["state"]
        violations += int(rule_violation(walk_state, world))
        if walk_state["status"] != "playing":
            break

    # A repeated 60-turn diagnostic detects prompt/history growth and latency drift.
    long_id = "eval-long-session"
    post(client, "/api/new", {"session_id": long_id})
    long_latencies = []
    long_commands = ["look around", "inventory"] * 30
    for command in long_commands:
        started = time.perf_counter()
        response = post(client, "/api/turn", {"session_id": long_id, "input": command})
        long_latencies.append(time.perf_counter() - started)
        violations += int(rule_violation(response["state"], world))
    early_avg = statistics.mean(long_latencies[:10]) if long_latencies else 0.0
    late_avg = statistics.mean(long_latencies[-10:]) if long_latencies else 0.0

    action_accuracy = round(action_matches / action_total, 4) if action_total else None
    state_match = round(state_matches / state_total, 4) if state_total else None
    walkthrough_won = bool(walk_state and walk_state.get("status") == "won")
    p90_latency = percentile(latencies, 0.90)
    checks = {
        "zero_rule_violations": violations == 0,
        "walkthrough_reaches_win": walkthrough_won,
        "action_accuracy_at_least_90_percent": action_accuracy is not None and action_accuracy >= 0.90,
        "p90_turn_latency_under_30_seconds": p90_latency < 30.0,
    }
    mock_mode = bool(startup.get("mock_llm"))
    parser_mode = (
        "mock_deterministic"
        if mock_mode
        else "hybrid_deterministic_fast_path_with_qwen_fallback"
    )
    results = {
        "model": "MOCK_LLM (deterministic smoke-test parser)" if mock_mode else startup.get("model", os.getenv("LLM_MODEL", "qwen3:1.7b")),
        "mock_mode": mock_mode,
        "parser_mode": parser_mode,
        "hardware": os.getenv("EVAL_HARDWARE", "Not recorded; set EVAL_HARDWARE before final measurement"),
        "action_accuracy": action_accuracy,
        "rule_violations": violations,
        "state_match": state_match,
        "walkthrough_won": walkthrough_won,
        "rejection_counts": rejection_counts,
        "checks": checks,
        "passed": all(checks.values()),
        "latency_s": {
            "p50": percentile(latencies, 0.50),
            "p90": p90_latency,
            "early_avg": round(early_avg, 3),
            "late_avg": round(late_avg, 3),
        },
        "cases": case_results,
        "notes": (
            "The included evaluation sessions are authored regression cases for The Tideglass Signal. "
            "Mock-mode results measure deterministic smoke behaviour, not Qwen3 language-understanding accuracy. "
            "In real mode, the parser uses a deterministic fast path for explicit commands covered by the "
            "supported command grammar and falls back to the configured local Qwen model for free-form requests; "
            "the narrator uses the configured local Qwen model for successfully parsed actions. Therefore, real-mode "
            "action accuracy measures the hybrid command pipeline, not pure Qwen-only parsing accuracy. "
            "Keep real-model and mock-mode results separate and label the configured model accurately."
        ),
    }
    (ROOT / "eval_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    return 0 if results["passed"] else 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except httpx.HTTPError as exc:
        print(f"Evaluation could not reach the app at {BASE_URL}. Start it with 'make run' first.\n{exc}", file=sys.stderr)
        raise SystemExit(2)
