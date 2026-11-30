# Three-minute demo recording guide

Use the hybrid parser build in real mode (`MOCK_LLM=0`) with local Qwen3:1.7B. Record the actual application and your own voice. Do not run the long hybrid evaluation just to record the demo; the hybrid build's automated tests and the earlier pure-Qwen baseline are documented separately.

## 0:00–0:25 — Product and trust boundary

Show the game screen and current state.

Say: "The Tideglass Signal is a local-first text adventure set in an eight-room coastal signal station. The local language model narrates outcomes and handles free-form command fallback. A deterministic Python engine validates every action and owns all game-state changes."

## 0:25–1:50 — Gameplay

Start a fresh session and enter:

1. `look around`
2. `take the rope and go east`
3. `go north` — this is intentionally invalid from the Map Gallery and should be rejected without changing the room.
4. `go south` — enter the Keeper's Kiosk.
5. `talk to Ivo what do you sell?`
6. `buy the iron key`

Show the state updates, rejection message, Ivo interaction and purchase. Do not fake a result if the live application behaves differently.

## 1:50–2:25 — Debug and architecture

Open the Debug panel and show parsed actions, validation outcomes and timing. Then show the README architecture diagram.

Say: "Clear, supported command forms use a deterministic fast path. Free-form requests can fall back to local Qwen. The engine validates actions before committing state, and Qwen narrates only the validated outcome."

## 2:25–2:55 — Honest evaluation results

Say: "My pure-Qwen3:1.7B baseline on an Intel Core i3 laptop with 8 GB RAM recorded 63 authored turns: 65.08 percent action accuracy, 52.38 percent state match, zero rule violations and 16.387 seconds p90 latency. The winning walkthrough did not complete, so this run did not pass all targets. I added a hybrid parser improvement based on the observed command errors. The hybrid version passed 63 automated regression tests, but I did not run a full live-model evaluation of that version."

## Before publishing

- Keep the exported video at or below three minutes.
- Use your own voice and show the real application.
- Do not show `.env` secrets or terminal credentials.
- Upload as an unlisted YouTube video or Google Drive file with "Anyone with the link" viewer access.
- Test the link in a private browser window and add it to README.
