@echo off
REM Run AIM.AI V3 from source (creates a virtual environment on first run).
if not exist .venv (
    py -3.12 -m venv .venv || exit /b 1
    call .venv\Scripts\activate.bat
    python -m pip install -r requirements.txt || exit /b 1
) else (
    call .venv\Scripts\activate.bat
)
python main.py
