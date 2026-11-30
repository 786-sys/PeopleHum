from __future__ import annotations

import sys
import time

import httpx

BASE = "http://127.0.0.1:8000"


def main() -> int:
    for _ in range(90):
        try:
            with httpx.Client(timeout=2) as client:
                health = client.get(f"{BASE}/api/health")
                info = client.get(f"{BASE}/api/startup-info")
                if health.status_code == 200 and health.json() == {"ok": True}:
                    data = info.json()
                    if data.get("mock_llm") is True:
                        print("The server on port 8000 is still in MOCK_LLM mode.")
                        print("Close the old app window, then rerun run_qwen_eval.bat.")
                        return 4
                    if data.get("model") != "qwen3:1.7b":
                        print(f"Expected qwen3:1.7b, but server reports {data.get('model')!r}.")
                        return 5
                    print("AI Game Master API is ready with real model qwen3:1.7b.")
                    return 0
        except (httpx.HTTPError, ValueError):
            pass
        time.sleep(2)
    print("The application did not become ready at http://127.0.0.1:8000.")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
