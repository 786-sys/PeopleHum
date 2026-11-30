# Submission package status

This archive assembles the project code and the documents required by the submission section shared by the candidate. It is **not yet a complete final portal upload** because several candidate-owned artifacts were not available to package.

## Included

- Working application source: FastAPI backend, browser UI, game world/rules and SQLite storage code.
- Evaluation runner, authored sessions, walkthrough and test suite.
- Product Brief (`BRIEF.md`), Decisions Log (`DECISIONS.md`) and AI Usage Log (`AI_LOG.md`).
- Git history (`.git/`) and screenshots.
- Mock regression report and pure-Qwen metrics summary transcribed from the candidate's terminal output.
- Demo script and recording checklist.

## Candidate must complete before portal upload

1. **Demo video:** Record the actual application in a video no longer than 3 minutes. Add it as `demo/demo.mp4`. A fake or screenshot-only substitute is intentionally not included.
2. **GitHub URL:** Publish/push this repository to GitHub and replace the placeholder in `GITHUB_REPOSITORY_URL.txt` and `README.md`. The local `.git` history is included, but the repository had no `origin` remote when this archive was assembled.
3. **Demo link:** Upload the MP4 to YouTube (unlisted) or Google Drive with reviewer access and fill `DEMO_VIDEO_URL.txt` and `README.md`.
4. **AI hours:** Fill the honest focused-hour entries in `AI_LOG.md`; no hours have been invented.
5. **Raw pure-Qwen report:** If available on the candidate computer, copy the original `eval_results_qwen3.json` into the submission as `eval_results_qwen3_pure_llm.json`. The included `eval_results_qwen3_pure_llm_summary.json` is explicitly only a summary transcribed from the console output.
6. **Final size:** Re-zip the updated folder and confirm the complete ZIP is under 25 MB.

## Evaluation honesty

The measured pure-Qwen3:1.7B baseline did not pass all configured targets: action accuracy 65.08%, state match 52.38%, zero rule violations, winning walkthrough false, p90 latency 16.387 seconds. The hybrid parser passed 63 automated tests in the packaging verification environment, but a full live-Qwen hybrid evaluation was not run. Do not report hybrid live-model metrics.
