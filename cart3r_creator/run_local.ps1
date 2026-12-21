Set-Location $PSScriptRoot
if (!(Test-Path .env)) { Copy-Item .env.example .env }
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
New-Item -ItemType Directory -Force -Path data | Out-Null
Start-Process powershell -ArgumentList '-NoExit','-Command','uvicorn app.main:app --host 127.0.0.1 --port 8000'
Start-Process powershell -ArgumentList '-NoExit','-Command','python -m app.bot_discord'
Write-Host "Web: http://127.0.0.1:8000/login"
Write-Host "Optional Telegram: python -m app.bot_telegram"
