from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "eval_results.json"
COPY = ROOT / "eval_results_qwen3.json"


def main() -> int:
    if not RESULTS.exists():
        print("eval_results.json was not created.")
        return 2
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    if data.get("mock_mode") is not False or data.get("model") != "qwen3:1.7b":
        print("Refusing to label this as a Qwen3 run: the result metadata is not real qwen3:1.7b.")
        return 3
    if not isinstance(data.get("cases"), list) or not data["cases"]:
        print("No evaluation cases were recorded.")
        return 4
    shutil.copy2(RESULTS, COPY)
    print(f"Verified real qwen3:1.7b run: {len(data['cases'])} sample turns recorded.")
    print(f"Parser mode: {data.get('parser_mode', 'legacy/unspecified')}")
    print(f"Action accuracy: {data.get('action_accuracy')}")
    print(f"State match: {data.get('state_match')}")
    print(f"Rule violations: {data.get('rule_violations')}")
    print(f"Walkthrough won: {data.get('walkthrough_won')}")
    print(f"Latency: {data.get('latency_s')}")
    print("Saved a separate copy to eval_results_qwen3.json.")
    if not data.get("passed"):
        print("WARNING: one or more evaluation targets did not pass. Keep these measured results honest; inspect cases before submission.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
