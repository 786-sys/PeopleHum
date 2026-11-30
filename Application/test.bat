@echo off
cd /d "%~dp0\backend"
set PYTHONPATH=.
python -m pytest -q tests
