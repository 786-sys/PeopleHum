# Install Ollama and run the local Qwen3 evaluation (Windows)

The assessment requires a local model at runtime. Do not substitute a hosted API.

## 1. Install Ollama

From **Windows CMD**, run this command (it invokes PowerShell for the official installer; see the [Ollama Windows download page](https://ollama.com/download/windows)):

```cmd
powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://ollama.com/install.ps1 | iex"
```

You can also run `irm https://ollama.com/install.ps1 | iex` directly in PowerShell.

Close and reopen CMD after installation so the `ollama` command is available. Start the Ollama app if it is not already running.

## 2. Check the model

From the project folder in CMD:

```cmd
ollama pull qwen3:1.7b
ollama list
```

The `run_qwen_eval.bat` helper in this package is configured for `qwen3:1.7b` as a smaller fallback for an 8 GB CPU-only laptop. The assessment brief identifies `qwen3:4b` as the grading target and asks candidates to test it at least once if possible; the smaller 1.7b run must be reported under its actual model name, never as 4b. Model sizes and runtime memory requirements vary by quantization, context length and Ollama version.

## 3. Run the automated real-model evaluation

Close any existing AI Game Master server window using port 8000. Then run:

```cmd
run_qwen_eval.bat
```

The script:

- verifies the Ollama service;
- pulls/verifies `qwen3:1.7b`;
- backs up existing mock results to `eval_results_mock.json`;
- changes `.env` to `MOCK_LLM=0` and `LLM_MODEL=qwen3:1.7b`;
- sets a 240-second request timeout for slower CPU inference;
- starts the app in a separate CMD window;
- verifies `/api/startup-info` reports `mock_llm: false` and `qwen3:1.7b`;
- runs the complete sample evaluation and walkthrough;
- writes real results to `eval_results.json` and copies them to `eval_results_qwen3.json`.

The script prompts for your actual CPU/RAM details. Enter the real hardware; do not guess.

## 4. Understand the result

A real-model run may have lower than 90% action accuracy or may fail a latency threshold on a CPU-only laptop. Do not edit the measured metrics to make them pass. Inspect each failed case and record what happened in `README.md` and `AI_LOG.md`.

To switch the application back to mock mode for UI work, close the app window, run `restore_mock_mode.bat`, and restart `run.bat`.

## 5. Troubleshooting

- If Ollama cannot connect, open the Ollama desktop app and retry.
- If port 8000 is already in use, close the old app window before starting the real evaluation.
- The included batch helper uses `qwen3:1.7b`. Do not label that run as Qwen3:4b. Attempt Qwen3:4b separately if the laptop can handle it and the assessment requires that trial.
- `reasoning_effort: none` is sent to Ollama to reduce unnecessary Qwen thinking tokens during CPU inference. Keep the measured latency values honest; the timeout is not a performance target.
