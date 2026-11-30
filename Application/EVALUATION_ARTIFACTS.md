# Evaluation artifacts and provenance

- `eval_results_mock.json` (and the current `eval_results.json`) is the deterministic mock-mode smoke result. It must not be represented as Qwen accuracy.
- `eval_results_qwen3_pure_llm_summary.json` contains the pure-Qwen metrics copied from the candidate's console output. It is not the original full case-level JSON report.
- `REAL_QWEN_BASELINE.md` documents the measured pure-Qwen baseline and the failed targets.
- `HYBRID_PARSER_CHANGE.md` describes the deterministic fast path and Qwen fallback. The hybrid code passed local tests, but it was not subjected to a full live-Qwen replay.
