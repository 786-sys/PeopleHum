from __future__ import annotations

import subprocess
import sys
import time
import urllib.error
import urllib.request

URL = "http://127.0.0.1:11434/api/tags"


def available() -> bool:
    try:
        with urllib.request.urlopen(URL, timeout=2) as response:
            return response.status == 200
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def main() -> int:
    if available():
        print("Ollama API is already available.")
        return 0

    try:
        creationflags = getattr(subprocess, "CREATE_NEW_CONSOLE", 0)
        subprocess.Popen(["ollama", "serve"], creationflags=creationflags)
    except FileNotFoundError:
        print("Ollama is not installed. Install it using the instructions in INSTALL_OLLAMA_WINDOWS.md.")
        return 2

    for _ in range(60):
        if available():
            print("Ollama API is ready.")
            return 0
        time.sleep(2)

    print("Ollama did not become available at http://127.0.0.1:11434.")
    print("Open the Ollama app and retry this script.")
    return 3


if __name__ == "__main__":
    raise SystemExit(main())
