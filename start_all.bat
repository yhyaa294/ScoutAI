@echo off
echo ==========================================
echo Starting ScoutAI Development Environment
echo ==========================================

echo.
echo [1/2] Starting Backend (FastAPI)...
start "ScoutAI Backend" cmd /k "backend\.venv\Scripts\activate && pip install -r backend\requirements.txt && playwright install chromium && uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000"

echo.
echo [2/2] Starting Frontend (Next.js)...
start "ScoutAI Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo ==========================================
echo ScoutAI is running!
echo Backend: http://localhost:8000/docs
echo Frontend: http://localhost:3000
echo ==========================================
pause
