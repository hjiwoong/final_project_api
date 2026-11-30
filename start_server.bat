@echo off
REM ===== Tonghaki demo server: double-click to start =====
REM 1) Put your ngrok domain below (no https://, no trailing /)
set DOMAIN=your-domain.ngrok-free.dev

cd /d %~dp0
if "%DOMAIN%"=="your-domain.ngrok-free.dev" (
  echo [ERROR] Open start_server.bat and set DOMAIN first.
  pause
  exit /b
)

set ACT=
if exist venv\Scripts\activate.bat set ACT=call venv\Scripts\activate.bat ^&^&
if exist .venv\Scripts\activate.bat set ACT=call .venv\Scripts\activate.bat ^&^&

start "SERVER (uvicorn)" cmd /k "%ACT% uvicorn main:app --host 0.0.0.0 --port 8000"
echo Waiting for the server to load the YOLO model...
timeout /t 8 /nobreak >nul
start "NGROK" cmd /k "ngrok http 8000 --url https://%DOMAIN%"
timeout /t 4 /nobreak >nul
start "" "https://%DOMAIN%/health"
start "" "https://%DOMAIN%/admin/"
echo.
echo Server : https://%DOMAIN%
echo Admin  : https://%DOMAIN%/admin/
echo Keep the two black windows open during the demo.
pause
