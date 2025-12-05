# ScoutAI Git Repair Script
# WARNING: This will completely reset your local git repository history.

Write-Host "==========================================" -ForegroundColor Red
Write-Host "   ScoutAI GIT HARD RESET TOOL" -ForegroundColor Red
Write-Host "==========================================" -ForegroundColor Red

# 1. Nuke .git folder (Force Reset)
if (Test-Path ".git") {
    Write-Host "[1/8] Deleting corrupted .git folder..." -ForegroundColor Yellow
    Remove-Item -Path ".git" -Recurse -Force -ErrorAction SilentlyContinue
} else {
    Write-Host "[1/8] No existing .git folder found." -ForegroundColor Green
}

# 2. Create .gitignore (Critical for preventing venv upload)
Write-Host "[2/8] Creating clean .gitignore..." -ForegroundColor Cyan
$gitignoreContent = @"
# Environment Variables
.env
.env.local
.env.*.local

# Backend - Python
backend/.venv/
backend/venv/
__pycache__/
*.py[cod]
*$py.class

# Frontend - Next.js
frontend/node_modules/
frontend/.next/
frontend/out/
frontend/build/
frontend/.vercel/
npm-debug.log*
yarn-debug.log*
yarn-error.log*

# IDEs & System
.vscode/
.idea/
.DS_Store
Thumbs.db
"@
Set-Content -Path ".gitignore" -Value $gitignoreContent

# 3. Initialize Git
Write-Host "[3/8] Initializing new git repository..." -ForegroundColor Cyan
git init

# 4. Configure User (Local Scope)
Write-Host "[4/8] Configuring local git user..." -ForegroundColor Cyan
git config user.email "yahya@scoutai.com"
git config user.name "Yahya Dev"
# Handle line endings for Windows
git config core.autocrlf true

# 5. Add Remote
Write-Host "[5/8] Adding remote origin..." -ForegroundColor Cyan
git remote add origin https://github.com/yhyaa294/ScoutAI.git

# 6. Stage Files
Write-Host "[6/8] Staging files (Skipping ignored files)..." -ForegroundColor Cyan
git add .

# 7. Commit
Write-Host "[7/8] Creating initial commit..." -ForegroundColor Cyan
git commit -m "Initial Commit (Clean)"

# 8. Force Push
Write-Host "[8/8] Pushing to GitHub (FORCE)..." -ForegroundColor Cyan
git branch -M main
git push -u origin main --force

Write-Host "==========================================" -ForegroundColor Green
Write-Host "   GIT REPAIR COMPLETE!" -ForegroundColor Green
Write-Host "   Your repository is now clean and synced." -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Green
Pause
