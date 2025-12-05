# ScoutAI Backend Repair Script

Write-Host "==========================================" -ForegroundColor Red
Write-Host "   ScoutAI Backend - RESET & REPAIR" -ForegroundColor Red
Write-Host "==========================================" -ForegroundColor Red

$BackendDir = "backend"
$VenvDir = "$BackendDir\.venv"
$PythonExe = "$VenvDir\Scripts\python.exe"
$PipExe = "$VenvDir\Scripts\pip.exe"
$PlaywrightExe = "$VenvDir\Scripts\playwright.exe"

# 1. Clean up old environment
if (Test-Path $VenvDir) {
    Write-Host "[1/5] Removing corrupted virtual environment..." -ForegroundColor Yellow
    Remove-Item -Path $VenvDir -Recurse -Force
}

# 2. Create new environment
Write-Host "[2/5] Creating fresh virtual environment..." -ForegroundColor Cyan
python -m venv $VenvDir

# 3. Upgrade PIP
Write-Host "[3/5] Upgrading PIP..." -ForegroundColor Cyan
& $PythonExe -m pip install --upgrade pip

# 4. Install Dependencies (Strict Versions)
Write-Host "[4/5] Installing strictly pinned dependencies..." -ForegroundColor Cyan
& $PipExe install -r "$BackendDir\requirements.txt"

# 5. Install Playwright Browser
Write-Host "[5/5] Installing Playwright Chromium..." -ForegroundColor Cyan
& $PlaywrightExe install chromium

Write-Host "==========================================" -ForegroundColor Green
Write-Host "   REPAIR COMPLETE!" -ForegroundColor Green
Write-Host "   You can now run: .\run_backend.ps1" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Pause
