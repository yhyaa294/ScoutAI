# ScoutAI Backend Launcher for Windows PowerShell

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "   ScoutAI Backend - Auto Launcher" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan

# Define paths
$BackendDir = "backend"
$VenvDir = "$BackendDir\.venv"
$PythonExe = "$VenvDir\Scripts\python.exe"
$PipExe = "$VenvDir\Scripts\pip.exe"
$UvicornExe = "$VenvDir\Scripts\uvicorn.exe"
$PlaywrightExe = "$VenvDir\Scripts\playwright.exe"

# 1. Check/Create Virtual Environment
if (-not (Test-Path $VenvDir)) {
    Write-Host "[1/4] Creating virtual environment..." -ForegroundColor Yellow
    python -m venv $VenvDir
} else {
    Write-Host "[1/4] Virtual environment found." -ForegroundColor Green
}

# 2. Install Dependencies
Write-Host "[2/4] Installing/Updating dependencies..." -ForegroundColor Yellow
& $PipExe install -r "$BackendDir\requirements.txt"

# 3. Install Playwright Browsers (Required for scraping)
Write-Host "[3/4] Verifying Playwright browsers..." -ForegroundColor Yellow
& $PlaywrightExe install chromium

# 4. Start Uvicorn Server
Write-Host "[4/4] Starting Server at http://127.0.0.1:8000" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop." -ForegroundColor Gray

# Run uvicorn as a module from the venv python to ensure path correctness
& $PythonExe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
