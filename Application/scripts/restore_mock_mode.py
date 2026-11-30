from pathlib import Path

root = Path(__file__).resolve().parents[1]
path = root / ".env"
example = root / ".env.example"
lines = path.read_text(encoding="utf-8").splitlines() if path.exists() else example.read_text(encoding="utf-8").splitlines()
updated = []
found = False
for line in lines:
    if line.strip().startswith("MOCK_LLM="):
        if not found:
            updated.append("MOCK_LLM=1")
            found = True
    else:
        updated.append(line)
if not found:
    updated.append("MOCK_LLM=1")
path.write_text("\n".join(updated) + "\n", encoding="utf-8")
print("Configured MOCK_LLM=1. Restart the application to apply it.")
