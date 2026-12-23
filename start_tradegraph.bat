
@echo off
title TradeGraph - Start Application

cd /d "%~dp0"

echo Starting TradeGraph Backend and Frontend...

start "TradeGraph Backend" cmd /k "venv\Scripts\activate.bat && python app.py"

timeout /t 3 /nobreak >nul

start "TradeGraph Frontend" cmd /k "cd frontend && npm run dev"

echo.
echo TradeGraph is starting...
echo Backend: http://127.0.0.1:5000
echo Frontend: http://localhost:5173

pause
