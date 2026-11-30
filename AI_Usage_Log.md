# AI usage log

This log records the AI assistance, tools and verification used during development. It distinguishes development assistance from the local model used by the running application and records the measured pure-Qwen baseline separately from the unbenchmarked hybrid-parser improvement.

## Tools used

- **ChatGPT:** architecture planning, implementation assistance, code review, test design, debugging, assessment-brief cross-checking, evaluation analysis and documentation drafting.
- **Ollama:** local runtime used to serve the language model on the candidate's machine.
- **Qwen3:1.7B:** local model used for action parsing and narration during the pure-Qwen baseline and the successful real-model end-to-end smoke test. The candidate reported an Intel Core i3 processor, 8 GB RAM and CPU-only inference. No cloud LLM API was used for these local inference tests.
- **Python, pytest and local terminal:** application execution, automated tests, API smoke tests, evaluation replay and packaging. These are development tools, not AI tools.

No additional AI tools or other disclosures were supplied by the candidate for this log.

## AI assistance and examples of prompts

1. "Design a modular architecture for a text adventure where code, not the LLM, enforces game rules."
2. "Implement a deterministic rule engine for movement, inventory, keys, trading and game-state invariants."
3. "Add unit tests for failed movement, item conservation, inventory limits and shop trades."
4. "Resolve relative environment paths from the project root so the app starts correctly when Uvicorn runs from the backend directory."
5. "Review the implementation against the assessment brief, identify hidden correctness issues, and add regression tests before packaging."
6. "Diagnose why the small local Qwen model produced malformed action JSON and improve compatibility without weakening action validation."
7. "Analyse the pure-Qwen evaluation failures and add a deterministic fast path for unambiguous supported commands, retaining Qwen fallback for free-form requests and Qwen narration."

## AI mistakes caught and corrected

- A generated path configuration initially interpreted relative `.env` paths from the current working directory. Since the Windows startup script changes into `backend`, it looked for `backend/game/world.yaml`. The defect was reproduced by starting the app from that directory. Relative paths now resolve from the project root and have regression tests.
- The first mock parser used an unanchored `ask` regex. The word "flask" therefore triggered an unintended `talk` action. The parser was changed to parse complete action clauses in order, and regression tests verify that taking or dropping the oil flask does not contact the shopkeeper.
- A buyback calculation used a shop's retail price for listed stock items rather than the item's configured value. It now follows the written rule: half the item's configured price, rounded down. A separate regression test covers the tonic's different retail and item prices.
- The small Qwen model sometimes returned a bare action object and used `optional_target` instead of the canonical `target` argument. A narrow normalizer accepts that exact shorthand while the canonical action validator still checks allowed types and arguments.
- The pure-Qwen run showed that the 1.7B model sometimes misclassified explicit movement, trade and talk commands. The hybrid parser improvement routes clear supported command forms through the deterministic parser and retains Qwen fallback for free-form inputs. The engine remains the only authority for state changes.

## Measured evaluation record

**Pure-Qwen baseline — 2026-11-30**

- Model: `qwen3:1.7b`
- Runtime: local Ollama, `MOCK_LLM=0`
- Hardware reported by candidate: Intel Core i3, 8 GB RAM, CPU-only
- Authored sample turns: 63
- Action accuracy: 65.08% (41/63)
- State match: 52.38% (33/63)
- Rule violations: 0
- Winning walkthrough: false (did not reach `won`)
- p50 latency: 14.627 seconds
- p90 latency: 16.387 seconds
- Outcome: zero-rule-violation and p90-latency checks passed; action-accuracy and winning-walkthrough targets failed.

A separate end-to-end real-Qwen smoke turn for `look around` returned HTTP 200; parser time was 4.27 seconds, narrator time 6.87 seconds, and total time 11.15 seconds. The debug record contained generated parser JSON and generated narration, confirming both local model calls were active.

**Hybrid parser version**

- Local automated test suite: 63 tests passed in 1.07 seconds in the development verification environment.
- The tests include authored action grammar coverage and a deterministic rule-engine winning-route simulation.
- A full 63-turn-plus-walkthrough live-Qwen evaluation of the hybrid parser was intentionally not run. No hybrid action-accuracy, state-match, p90-latency or live winning-walkthrough metric is claimed. The pure-Qwen baseline above remains the measured live-model evaluation.

**Qwen3:4B**

A download was attempted on the candidate machine but failed due to a network timeout after partial download. No Qwen3:4B evaluation result is claimed.

## Time spent

The candidate supplied the following focused-work estimates. These are candidate-reported estimates, not automatically tracked timings.

- Planning and architecture: **1.5 hours**
- Implementation and debugging: **3.0 hours**
- Testing and evaluation: **1.5 hours**
- UI, documentation and recording: **1.5 hours**
- **Total focused hours: 7.5 hours**

## Remaining candidate actions

- Record the actual application with the candidate's own voice and add the shareable video link to README.
- Review this log once more before submission and ensure the tool list and time estimates remain accurate.

## Evidence file note

`eval_results_qwen3_pure_llm_summary.json` is a transparent summary transcribed from the candidate-provided terminal output. The original full case-level `eval_results_qwen3.json` was not supplied as an upload to the packaging workspace; do not treat the summary as the raw report. Copy the original file from the candidate machine if available.
