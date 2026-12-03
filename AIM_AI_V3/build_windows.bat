@echo off
REM Build AIM.AI V3 for Windows. Run from the project folder in a terminal.
REM Optional: Inno Setup 6 (ISCC.exe on PATH or in its default folder) builds an installer.
REM Optional: set AIMAI_SIGN_PFX (and AIMAI_SIGN_PASSWORD) to sign with your own certificate.
setlocal
if not exist .venv (
    py -3.12 -m venv .venv || goto :error
)
call .venv\Scripts\activate.bat || goto :error
python -m pip install --upgrade pip || goto :error
python -m pip install -r requirements.txt || goto :error
python -m pytest -q tests || goto :error
pyinstaller build\aim_ai.spec --noconfirm || goto :error

if defined AIMAI_SIGN_PFX (
    echo Signing the executable...
    signtool sign /f "%AIMAI_SIGN_PFX%" /p "%AIMAI_SIGN_PASSWORD%" /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 dist\AIM_AI_V3\AIM_AI_V3.exe || goto :error
)

set ISCC=
where ISCC.exe >nul 2>nul && set ISCC=ISCC.exe
if not defined ISCC if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set ISCC="%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if defined ISCC (
    %ISCC% build\installer.iss || goto :error
    if defined AIMAI_SIGN_PFX (
        signtool sign /f "%AIMAI_SIGN_PFX%" /p "%AIMAI_SIGN_PASSWORD%" /fd SHA256 /tr http://timestamp.digicert.com /td SHA256 dist\AIM_AI_V3_Setup.exe || goto :error
    )
    echo Installer: dist\AIM_AI_V3_Setup.exe
) else (
    echo Inno Setup not found - skipped the installer. The app is in dist\AIM_AI_V3\
)
echo.
echo Build complete: dist\AIM_AI_V3\AIM_AI_V3.exe
exit /b 0
:error
echo Build failed with error %errorlevel%.
exit /b %errorlevel%
