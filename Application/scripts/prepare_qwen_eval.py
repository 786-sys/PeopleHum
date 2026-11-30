from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV_PATH = ROOT / ".env"
EXAMPLE_PATH = ROOT / ".env.example"
RESULTS_PATH = ROOT / "eval_results.json"
MOCK_BACKUP = ROOT / "eval_results_mock.json"
PURE_QWEN_BACKUP = ROOT / "eval_results_qwen3_pure_llm.json"


def upsert_env(lines: list[str], key: str, value: str) -> list[str]:
    prefix = f"{key}="
    replacement = f"{prefix}{value}"
    found = False
    output: list[str] = []
    for line in lines:
        if line.strip().startswith(prefix):
            if not found:
                output.append(replacement)
                found = True
            # Drop duplicate definitions so dotenv behaviour is unambiguous.
        else:
            output.append(line)
    if not found:
        output.append(replacement)
    return output


def main() -> int:
    if not ENV_PATH.exists():
        shutil.copy2(EXAMPLE_PATH, ENV_PATH)
        print("Created .env from .env.example")

    if RESULTS_PATH.exists():
        try:
            current = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
            if current.get("mock_mode") is True and not MOCK_BACKUP.exists():
                shutil.copy2(RESULTS_PATH, MOCK_BACKUP)
                print("Preserved prior mock metrics as eval_results_mock.json")
            elif (
                current.get("mock_mode") is False
                and current.get("model") == "qwen3:1.7b"
                and "parser_mode" not in current
                and not PURE_QWEN_BACKUP.exists()
            ):
                shutil.copy2(RESULTS_PATH, PURE_QWEN_BACKUP)
                print("Preserved prior LLM-only Qwen metrics as eval_results_qwen3_pure_llm.json")
        except (OSError, json.JSONDecodeError):
            print("Warning: existing eval_results.json could not be parsed; no backup made")

    lines = ENV_PATH.read_text(encoding="utf-8").splitlines()
    for key, value in {
        "MOCK_LLM": "0",
        "LLM_BASE_URL": "http://localhost:11434/v1",
        "LLM_MODEL": "qwen3:1.7b",
        "LLM_API_KEY": "none",
        "LLM_TIMEOUT_SECONDS": "240",
    }.items():
        lines = upsert_env(lines, key, value)
    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Configured .env for the real local qwen3:1.7b model (MOCK_LLM=0).")
    print("Existing mock results, when present, are preserved separately.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
