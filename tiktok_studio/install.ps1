# One-time setup on Windows, then start the studio.
# Run in PowerShell from this folder:  powershell -ExecutionPolicy Bypass -File install.ps1
# Re-running is safe: it skips steps that are already done.
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) {
    winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements
    $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" + [Environment]::GetEnvironmentVariable("Path", "User")
    if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { throw "ffmpeg installed: open a new PowerShell window and run this script again." }
}
if (-not (Get-Command py -ErrorAction SilentlyContinue) -and -not (Get-Command python -ErrorAction SilentlyContinue)) {
    winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements
    throw "Python installed: open a new PowerShell window and run this script again."
}
$py = if (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { "python" }
if (-not (Test-Path .venv)) { & $py -m venv .venv }
& .venv\Scripts\python.exe -m pip install -q --upgrade pip
& .venv\Scripts\python.exe -m pip install -q -e ".[llm,voice]"
if ($LASTEXITCODE -ne 0) { throw "pip install failed" }

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    $key = & .venv\Scripts\studio.exe keygen
    (Get-Content .env) -replace '^STUDIO_SECRET_KEY=.*', "STUDIO_SECRET_KEY=$key" | Set-Content .env
    Write-Host "Created .env with a new STUDIO_SECRET_KEY. Add API keys there if you have them."
}

Write-Host "Starting the studio at http://127.0.0.1:8000 (Ctrl+C to stop)."
& .venv\Scripts\studio.exe serve
