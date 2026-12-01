@echo off
REM Build AIM.AI V3 for Windows. Run from the project folder in a terminal.
setlocal
if not exist .venv (
    py -3.12 -m venv .venv || goto :error
)
call .venv\Scripts\activate.bat || goto :error
python -m pip install --upgrade pip || goto :error
python -m pip install -r requirements.txt || goto :error
python -m pytest -q tests || goto :error
pyinstaller build\aim_ai.spec --noconfirm || goto :error
echo.
echo Build complete: dist\AIM_AI_V3\AIM_AI_V3.exe
exit /b 0
:error
echo Build failed with error %errorlevel%.
exit /b %errorlevel%
