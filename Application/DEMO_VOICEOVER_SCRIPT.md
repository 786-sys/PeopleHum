# AI Game Master — three-minute demo voiceover

**Record in your own voice.** The suggested run is the hybrid parser in real mode (`MOCK_LLM=0`) with local Qwen3:1.7B narration. Do not imply the full hybrid model evaluation was run. Aim for 2:40–2:55 including typing and screen changes.

## 0:00–0:25 — Introduce the product

"Hello, I'm Taha. This is The Tideglass Signal, a local-first text adventure set in an eight-room coastal signal station. The goal is to restore the beacon. The system uses a local language model for narration and for free-form command fallback, while a deterministic Python rule engine validates actions and owns the game state."

**Show:** browser game, current room, health, coins and inventory. Briefly show the local Qwen3:1.7B configuration with `MOCK_LLM=0` (do not show secrets).

## 0:25–1:50 — Gameplay and rule enforcement

Start a fresh session and type:

1. `look around`
2. `take the rope and go east`
3. `go north` — from the Map Gallery, this exit does not exist.
4. `go south` — enter the Keeper's Kiosk.
5. `talk to Ivo what do you sell?`
6. `buy the iron key`

Say:

"The parser preserves the order of a multi-action command. The engine rejects an unavailable exit without changing the room. The player can then reach Ivo, ask about the shop and purchase the listed key. The model cannot invent an exit, grant an item or bypass the shop's price and stock rules."

**Show:** the state update after taking the rope, the rejected move, Ivo's kiosk, the purchase and updated coins/inventory.

## 1:50–2:25 — Debugging and architecture

Open the Debug panel and show the latest parsed action, validation result and timing. Then show the README architecture diagram.

Say:

"The turn flow is player input, hybrid parsing, schema validation, deterministic rule execution, SQLite persistence and narration from the validated outcome. Clear supported commands take the deterministic fast path; free-form inputs can fall back to local Qwen. The model never edits state directly."

## 2:25–2:55 — Evaluation honesty and close

Say:

"I also measured a pure-Qwen3:1.7B baseline on my Intel Core i3 laptop with 8 GB RAM. Across 63 authored turns, action accuracy was 65.08 percent, state match was 52.38 percent, rule violations were zero, and p90 latency was 16.387 seconds. The winning walkthrough did not complete, so I did not count that run as a pass. I added a hybrid parser improvement based on those errors. The hybrid build passed 63 automated tests, but I have not run a full live-model evaluation of that version. Thank you."

## Recording rules

- Keep the exported video at or below three minutes.
- Use your own voice and record the real application; do not fake a command or result.
- Use the hybrid build if demonstrating the deterministic fast path. Make sure `.env` has `MOCK_LLM=0` and the local Qwen model configured.
- If a command behaves differently, show the actual output and explain it honestly.
- Upload as an unlisted YouTube video or Google Drive link with access enabled for anyone with the link. Test the URL in a private browser window before adding it to README.
