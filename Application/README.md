# AI Game Master — The Tideglass Signal

A local-first, family-friendly text adventure built for the peopleHum AI Game Master assessment. The player explores an original eight-room coastal signal station. The current real-mode implementation uses a **hybrid action parser**: clear, explicitly supported commands are parsed deterministically; free-form requests fall back to the configured local LLM. The local LLM narrates outcomes, while deterministic Python code validates every action and owns all game-state changes.

## Quick start — Windows CMD

Requires Python 3.10 or newer.

```cmd
python -m venv .venv
.venv\Scripts\activate
pip install -r backend\requirements.txt
copy .env.example .env
run.bat
```

Open http://localhost:8000. The example configuration starts in `MOCK_LLM=1` so the interface and deterministic rules can be explored without Ollama.

To use local Qwen3 narration and Qwen fallback for free-form commands, install Ollama and download the model:

```cmd
ollama pull qwen3:1.7b
```

Set the following in `.env`:

```env
MOCK_LLM=0
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=qwen3:1.7b
LLM_API_KEY=none
LLM_TIMEOUT_SECONDS=240
```

Then start the app with `run.bat`. In this mode, clear commands covered by the supported grammar are handled deterministically; unsupported/free-form requests go to local Qwen. The narrator uses local Qwen for successfully executed actions. Do not describe the hybrid parser as pure-LLM parsing.

## Tests

From the project root, in a second CMD window:

```cmd
test.bat
```

The packaged hybrid parser version was checked with the local test suite: **63 tests passed**. These tests cover action parsing, game rules, persistence, API contracts, transaction safety and the authored command cases. This is a deterministic/software regression result; it is not a fresh full live-Qwen evaluation.

## Game world

`game/world.yaml` defines the original Tideglass Signal world: eight rooms, twelve items, two key-locked exits, one shopkeeper (Ivo), an inventory limit of five, and the beacon restoration objective. `game/RULES.md` documents the rules enforced by the deterministic engine. Neither model output nor player text can override those rules.

## Architecture

```text
Browser UI
   |
FastAPI (/api/health, /api/new, /api/turn)
   |
Turn service ------------------------- JSONL turn log
   |
Hybrid action parser
   |-- deterministic fast path for clear supported commands
   |-- local Qwen fallback for free-form requests
   |
Action-schema validation
   |
Deterministic Python rule engine <--- game/world.yaml + game/RULES.md
   |
Candidate state on a copy
   |
Local Qwen narrator (validated outcomes only)
   |
SQLite commit
   |
JSON response to UI
```

- `backend/app/ai/parser.py`: converts player text into a constrained ordered action list.
- `backend/app/game/engine.py`: validates movement, keys, inventory, item use, trading, health, coins and terminal state.
- `backend/app/ai/narrator.py`: narrates validated results and authoritative state.
- `backend/app/services/turn_service.py`: coordinates parsing, execution, narration and persistence.
- `backend/app/storage/database.py`: persists each session in SQLite.
- `backend/app/logging/turn_logger.py`: records model input/output, parsed actions, validation outcomes and timings.
- `frontend/`: lightweight browser UI with story, state, controls and debug views.

## Evaluation evidence and limitations

### Pure-Qwen baseline (measured on the candidate laptop)

On 2026-11-30, the candidate ran the authored evaluation with `MOCK_LLM=0`, `LLM_MODEL=qwen3:1.7b`, on an Intel Core i3 / 8 GB RAM / CPU-only machine. The report identified `mock_mode=false` and recorded 63 sample turns:

| Metric | Measured result | Configured target |
|---|---:|---:|
| Action accuracy | **65.08%** (41/63) | ≥90% |
| State match | **52.38%** (33/63) | Diagnostic metric |
| Rule violations | **0** | 0 |
| Winning walkthrough | **Not won** | Must reach win |
| p50 turn latency | **14.627 s** | — |
| p90 turn latency | **16.387 s** | <30 s |

The pure-Qwen run passed the zero-rule-violations and p90-latency checks. It did not pass the action-accuracy target or winning-walkthrough check. Errors included misclassification of some movement, trade and conversation commands; the deterministic engine rejected invalid actions without corrupting game state. A machine-readable metrics summary transcribed from the supplied terminal output is included as `eval_results_qwen3_pure_llm_summary.json`. The original full candidate-machine `eval_results_qwen3.json` file was not uploaded into this packaging workspace, so the summary explicitly identifies itself as a transcription and does not claim to contain the raw case array. Copy the original report from the candidate machine into the ZIP if available. Do not replace these figures with mock metrics or describe this run as passing.

### Hybrid parser improvement

After inspecting those failures, a hybrid fast path was added for clear commands covered by the explicit command grammar. Free-form requests still fall back to Qwen; Qwen remains the narrator; the deterministic rule engine remains authoritative. The hybrid version passed the local 63-test automated suite, including the authored action inputs and a rule-engine winning-route simulation. **A full live-Qwen hybrid evaluation was intentionally not run. Therefore no measured hybrid action-accuracy or hybrid walkthrough score is claimed.**

### Mock baseline

`eval_results_mock.json` is a separate deterministic smoke baseline. It verifies the mock workflow and must not be presented as real-Qwen language-understanding performance. Check `mock_mode` and `parser_mode` before quoting any report.

## Repository and demo links

- **GitHub repository:** `ADD_PUBLIC_OR_REVIEWER-ACCESSIBLE_REPOSITORY_URL_HERE` (no Git remote was configured when this bundle was assembled; local Git history is included).
- **Demo video (3 minutes or less):** `ADD_SHAREABLE_VIDEO_URL_HERE`. The actual MP4 must also be placed at `demo/demo.mp4` before submission.

The actual screen-recorded demo is not included yet because no MP4 or shareable link was provided. Record the real application in your own voice, no longer than three minutes, using `DEMO_VOICEOVER_SCRIPT.md` and `DEMO_RECORDING_CHECKLIST.md`. Do not represent the pure-Qwen baseline as passing; explain that the hybrid build passed local regression tests but did not receive a full live-Qwen evaluation.

## Environment variables

See `.env.example`. Supported settings include `MOCK_LLM`, `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`, `LLM_TIMEOUT_SECONDS`, `APP_HOST`, `APP_PORT`, `WORLD_PATH`, `DATABASE_PATH` and `TURN_LOG_PATH`. Relative paths resolve from the project root.

## Known limitations

- The deterministic command grammar intentionally covers a limited set of explicit command patterns. Free-form requests use local Qwen and may need clarification.
- The pure-Qwen 1.7B baseline did not meet the configured action-accuracy or winning-walkthrough targets; see the measured baseline above.
- The hybrid parser passed local regression tests but has not had a complete live-Qwen replay. Do not claim measured hybrid scores.
- Item effects currently support `required_room`, `health_delta`, `set_flag` and `consume`.
- Each session is autosaved to SQLite. Save creates an explicit snapshot; Load restores it (or resumes the autosaved session if no explicit snapshot exists). One snapshot per session is supported.
- The debug view focuses on the latest turn; complete structured turn data is also written to `data/turns.jsonl`.

## Submission checklist

- [x] Run the local automated regression suite: 63 tests passed for the hybrid code package.
- [x] Run a pure-Qwen3:1.7B evaluation and record the measured result honestly (65.08% action accuracy, 52.38% state match, zero rule violations, walkthrough not won, p90 16.387 s).
- [x] Implement a hybrid parser improvement based on observed pure-Qwen errors; do not claim full live-model validation of the hybrid change.
- [ ] Copy the actual candidate-machine `eval_results_qwen3.json` to `eval_results_qwen3_pure_llm.json` in this submission folder if it is not already present.
- [ ] Enter the candidate's honest focused hours in `AI_LOG.md`; no hours are invented or inferred from chat timestamps.
- [ ] Record and review the three-minute demo in the candidate's own voice, then add a shareable link above.
- [ ] Review `BRIEF.md` and `DECISIONS.md` against the final implementation.
- [ ] Create the final ZIP under 25 MB; include `.git`; exclude `.env`, model weights, virtual environments, caches and generated build folders.


## Final package readiness

The source code, backend, web UI, evaluation scripts, Product Brief, Decisions Log, AI Usage Log, Git history, screenshots and evaluation evidence are included. Before uploading this ZIP to the assessment portal, the candidate must still: (1) replace the GitHub URL placeholder with the actual repository URL and push the included Git history, (2) record and add `demo/demo.mp4` (maximum 3 minutes) and its shareable URL, (3) fill honest focused development hours in `AI_LOG.md`, and (4) copy the original full pure-Qwen JSON report from the candidate machine if it is available. These are clearly called out in `SUBMISSION_STATUS.md`.
