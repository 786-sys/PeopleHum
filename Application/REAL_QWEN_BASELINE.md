# Pure-Qwen3:1.7B baseline — recorded result

**Run date:** 2026-11-30  
**Model:** `qwen3:1.7b`  
**Runtime:** local Ollama, `MOCK_LLM=false`  
**Hardware reported:** Intel Core i3, 8 GB RAM, CPU-only  
**Recorded sample:** 63 authored turns

| Metric | Result | Target / interpretation |
|---|---:|---|
| Action accuracy | 65.08% (41/63) | Target ≥90%; not met |
| State match | 52.38% (33/63) | Diagnostic metric; weak due to action errors cascading into later state |
| Rule violations | 0 | Target 0; met |
| Walkthrough won | false | Target true; not met |
| p50 latency | 14.627 s | Measured |
| p90 latency | 16.387 s | Target <30 s; met |

**Overall:** this pure-Qwen run did not pass the configured evaluation targets. The state engine did not record rule violations, and latency was within the configured p90 limit, but Qwen3:1.7B misinterpreted some explicit directions, shop/trade commands and dialogue. Those errors caused later expected state changes and the winning walkthrough to fail.

A later successful real-mode smoke turn (`look around`) returned HTTP 200 and confirmed both model stages were active: parser 4.27 s, deterministic engine 0.18 s, narrator 6.87 s, total 11.15 s.

## Follow-up code change

The hybrid parser uses deterministic handling for clear supported command forms, retains Qwen fallback for free-form commands and continues using Qwen for narration. The local hybrid regression suite passed 63 tests in 1.07 s, including authored action grammar and a deterministic rule-engine winning-route simulation. A full live-Qwen hybrid evaluation was not run. Therefore this file reports only the pure-Qwen baseline and makes no hybrid runtime accuracy claim.
