@echo off
setlocal
cd /d "%~dp0"
title AI Game Master - Qwen3:1.7b Hybrid Evaluation

if exist ".venv\Scripts\activate.bat" call ".venv\Scripts\activate.bat"

echo ============================================================
echo AI Game Master - REAL Qwen3:1.7b HYBRID EVALUATION
echo ============================================================
echo This uses a deterministic fast path for clear commands and local Qwen3 for free-form fallback and narration.
echo Close any old AI Game Master server window using port 8000 first.
echo.

where ollama >nul 2>&1
if errorlevel 1 (
  echo Ollama is not installed or not on PATH.
  echo Follow INSTALL_OLLAMA_WINDOWS.md, reopen CMD, then retry.
  pause
  exit /b 2
)

python -c "import httpx, fastapi, yaml, uvicorn" >nul 2>&1
if errorlevel 1 (
  echo Python dependencies are missing. Installing backend requirements...
  python -m pip install -r backend\requirements.txt
  if errorlevel 1 (
    echo Dependency installation failed.
    pause
    exit /b 3
  )
)

python scripts\wait_for_ollama.py
if errorlevel 1 (
  pause
  exit /b 4
)

echo.
echo Pulling/verifying qwen3:1.7b. The model download is approximately 1.4 GB.
ollama pull qwen3:1.7b
if errorlevel 1 (
  echo Model pull failed. Check the Ollama app and internet connection.
  pause
  exit /b 5
)

set /p EVAL_HARDWARE=Enter actual hardware, e.g. Intel Core i3, 8 GB RAM, CPU only: 
if "%EVAL_HARDWARE%"=="" set EVAL_HARDWARE=Not recorded by candidate
set EVAL_REQUEST_TIMEOUT_SECONDS=240
set REQUIRE_REAL_MODEL=1
rem Clear inherited values so .env is the source of runtime model configuration.
set MOCK_LLM=
set LLM_MODEL=
set LLM_BASE_URL=
set LLM_API_KEY=
set LLM_TIMEOUT_SECONDS=

python scripts\prepare_qwen_eval.py
if errorlevel 1 (
  pause
  exit /b 6
)

echo.
echo Starting the application in a separate window with MOCK_LLM=0...
start "AI Game Master - Qwen3:1.7b" "%ComSpec%" /k ""%~dp0run.bat""

python scripts\wait_for_real_app.py
if errorlevel 1 (
  echo Could not verify a real Qwen3 server. No real-model result will be claimed.
  pause
  exit /b 7
)

echo.
echo Running all authored evaluation sessions and the winning walkthrough.
python eval\run_eval.py
set EVAL_EXIT=%ERRORLEVEL%

python scripts\verify_real_eval.py
if errorlevel 1 (
  echo The generated report could not be verified as a real Qwen3 run.
  pause
  exit /b 8
)

echo.
if "%EVAL_EXIT%"=="0" (
  echo Hybrid parser + Qwen3 evaluation completed and all configured checks passed.
) else (
  echo Hybrid parser + Qwen3 evaluation completed, but one or more configured targets failed.
  echo Keep the measured report and inspect eval_results.json. Do not edit the metrics manually.
)
echo Main report: eval_results.json
echo Qwen3 backup: eval_results_qwen3.json
echo Mock baseline, if present: eval_results_mock.json
echo.
echo The application server remains open in its separate window.
echo Close that window when finished.
pause
exit /b 0
