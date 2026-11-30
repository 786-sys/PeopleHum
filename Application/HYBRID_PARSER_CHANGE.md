# Hybrid parser change (real-mode accuracy fix)

## Why this change was made

The first pure-Qwen3:1.7B run had 65.08% action accuracy and 52.38% state match. The main errors were simple explicit commands being misclassified (for example, `go south` becoming `look`, a `buy` becoming `take`, or a direction being omitted). The deterministic command grammar already present in the project matched all 63 authored sample inputs exactly and, when passed to the deterministic rule engine, completed the 15-step winning walkthrough.

## New behavior

- `MOCK_LLM=1`: keeps the deterministic parser/narrator smoke mode.
- `MOCK_LLM=0`: first parses high-confidence commands covered by the explicit supported grammar; if that grammar does not recognize the request, the request falls back to the configured local Qwen model.
- Explicit attempts to override game instructions or directly mutate game state are rejected with clarification rather than sent through as game actions.
- The narrator continues to use the configured local Qwen model for successfully parsed actions.
- The report includes `parser_mode=hybrid_deterministic_fast_path_with_qwen_fallback` and explains that action accuracy is a hybrid-pipeline metric, not a pure Qwen-only parsing metric.

## Verification

The test suite validates all 63 authored action inputs, the full winning walkthrough through the deterministic rule engine, prompt-override handling, and Qwen fallback for free-form requests.

## Reporting guidance

Keep the previous LLM-only Qwen result as a separate baseline (`eval_results_qwen3_pure_llm.json`) and do not overwrite or mislabel it. The new real-mode report should be described as the hybrid parser with Qwen3:1.7B fallback/narration.
