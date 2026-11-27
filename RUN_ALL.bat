@echo off
title XClone-DSA - All Services Launcher
cd /d "E:\College\DSA 2"

echo ===================================================
echo Starting Backend Server on 0.0.0.0:4000...
echo ===================================================
start "XClone Server (0.0.0.0:4000)" powershell -NoExit -Command "cd 'E:\College\DSA 2'; .\.venv\Scripts\uvicorn.exe src.server.main:app --host 0.0.0.0 --port 4000"

timeout /t 2 /nobreak >nul

echo ===================================================
echo Starting Web Application on http://localhost:8080...
echo ===================================================
start "XClone Web App (Port 8080)" powershell -NoExit -Command "cd 'E:\College\DSA 2'; .\.venv\Scripts\python.exe -m http.server 8080 --directory src\mobile\build\web"

timeout /t 1 /nobreak >nul

echo ===================================================
echo Starting Tracer GUI...
echo ===================================================
start "XClone Tracer GUI" powershell -NoExit -Command "cd 'E:\College\DSA 2'; .\.venv\Scripts\python.exe src\tracer_gui\console.py"

echo.
echo All 3 programs launched in their own windows!
echo Web App: http://localhost:8080
echo Server:  http://0.0.0.0:4000
echo Tracer:  Connected to ws://localhost:4000/trace
echo.
pause
