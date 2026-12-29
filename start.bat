@echo off
rem Starts the backend and the frontend, then opens the portal in your browser.
cd /d "%~dp0"
start "Backend - keep open" /d "%~dp0backend" cmd /k venv\Scripts\python -m uvicorn app.main:app --port 8000
start "Frontend - keep open" /d "%~dp0frontend" cmd /k npm run dev
timeout /t 8 /nobreak >nul
start "" http://localhost:3000
