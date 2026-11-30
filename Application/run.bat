@echo off
cd /d "%~dp0"
if not exist .env copy .env.example .env >nul
cd /d "%~dp0\backend"
set PYTHONPATH=.
python -m app
