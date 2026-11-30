# Product brief — The Tideglass Signal

## Player and experience

The player explores an eight-room coastal signal station and works to restore its beacon before the weather closes the channel. The experience is a compact text adventure in which players can use supported natural-language commands.

## What makes it fun and fair

The station includes two locked passages, a small shop run by Ivo, optional equipment and a clear restoration objective. A deterministic Python rule engine validates actions and owns all state changes. Model output cannot invent items, open locked doors, grant coins or declare victory.

## What is built

The application includes a FastAPI backend, lightweight browser UI, YAML-configured game world, deterministic rule engine, SQLite persistence, debug/turn logging, automated tests and authored evaluation sessions. In real mode, a hybrid parser handles clear commands covered by its explicit grammar deterministically and falls back to local Qwen3:1.7B for free-form requests. Qwen3:1.7B also narrates validated outcomes. Mock mode is available for deterministic smoke testing.

## Measured evidence

The pure-Qwen3:1.7B baseline was measured on 2026-11-30 on an Intel Core i3 / 8 GB RAM / CPU-only laptop: 63 authored turns, 65.08% action accuracy, 52.38% state match, zero rule violations, a walkthrough that did not reach `won`, p50 latency 14.627 seconds and p90 latency 16.387 seconds. The pure-Qwen run did not pass all configured targets. The hybrid parser change was then covered by 63 automated regression tests and a deterministic winning-route simulation; a full live-Qwen hybrid replay was not run. See `REAL_QWEN_BASELINE.md` and `HYBRID_PARSER_CHANGE.md`.

## What is deliberately out of scope

Graphics, sound, combat, multiplayer, accounts, cloud deployment, streaming narration, named multi-slot saves and additional rooms/items are out of scope. The project focuses on the trust boundary between a probabilistic model and deterministic game rules.

## What would come next

Run a full live-Qwen evaluation of the hybrid parser on the target machine, broaden command coverage based on observed user phrasing, and add more adversarial and multi-turn regression cases.
