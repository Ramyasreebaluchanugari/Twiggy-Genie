
@echo off
title Twiggy Genie - Start All Services

cd /d D:\twiggy-genie

echo ====================================
echo       TWIGGY GENIE STARTING
echo ====================================

echo Starting FastAPI Backend...
start "Twiggy Backend" cmd /k "cd /d D:\twiggy-genie && .venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8002"

timeout /t 3 /nobreak >nul

echo Starting MCP Server...
start "Twiggy MCP" cmd /k "cd /d D:\twiggy-genie && .venv\Scripts\python.exe -m backend.mcp_server"

timeout /t 3 /nobreak >nul

echo Starting Order Simulator...
start "Twiggy Simulator" cmd /k "cd /d D:\twiggy-genie && .venv\Scripts\python.exe -m backend.order_simulator"

timeout /t 2 /nobreak >nul

echo Starting Frontend...
start "Twiggy Frontend" cmd /k "cd /d D:\twiggy-genie && .venv\Scripts\python.exe -m http.server 5501"

timeout /t 3 /nobreak >nul

start http://localhost:5501/frontend/index.html

echo.
echo Twiggy Genie services started!
echo Keep all service windows open.
pause
