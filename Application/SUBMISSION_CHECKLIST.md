# Final submission checklist

- [ ] Review README, BRIEF and DECISIONS against the code being submitted.
- [ ] Review `AI_LOG.md`; add any missing AI tools and enter honest focused hours. Do not infer hours from chat timestamps.
- [ ] Keep `REAL_QWEN_BASELINE.md` with the submission so the measured pure-Qwen result and failed targets are transparent.
- [ ] If copying the full candidate-machine `eval_results_qwen3.json`, rename it to `eval_results_qwen3_pure_llm.json` and ensure it is the exact file from the 2026-11-30 pure-Qwen run.
- [ ] Use the hybrid parser code only with its accurate description: deterministic fast path for clear commands, Qwen fallback for free-form requests, Qwen narration. Full live hybrid evaluation was not run.
- [ ] Record the three-minute demo in your own voice. Use `DEMO_VOICEOVER_SCRIPT.md` and `DEMO_RECORDING_CHECKLIST.md`.
- [ ] Add the unlisted YouTube or Google Drive video link to README and test access in a private browser window.
- [ ] Create a final ZIP under 25 MB. Include `.git`; exclude `.env`, model weights, `.venv`, `__pycache__`, caches and generated build folders.
- [ ] Open the final ZIP in a fresh folder and confirm it contains the source, README, tests, evaluation evidence, AI log and demo link.
