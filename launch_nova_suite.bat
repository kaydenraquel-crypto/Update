@echo off
echo ===============================================
echo    NovaSignal Desktop Suite Launcher
echo ===============================================
echo.

:: Set window title
title NovaSignal Suite Launcher

:: Change to project directory
cd /d "%~dp0"

:: Create logs directory if it doesn't exist
if not exist "logs" mkdir logs

:: Get timestamp for log files
for /f "tokens=2 delims==" %%a in ('wmic OS Get localdatetime /value') do set "dt=%%a"
set "YY=%dt:~2,2%" & set "YYYY=%dt:~0,4%" & set "MM=%dt:~4,2%" & set "DD=%dt:~6,2%"
set "HH=%dt:~8,2%" & set "Min=%dt:~10,2%" & set "Sec=%dt:~12,2%"
set "timestamp=%YYYY%-%MM%-%DD%_%HH%-%Min%-%Sec%"

echo [%time%] Starting NovaSignal Desktop Suite...
echo.

:: Kill any existing processes to avoid conflicts
echo [%time%] Cleaning up existing processes...
taskkill /f /im "python.exe" 2>nul
taskkill /f /im "NovaSignalDesktop.exe" 2>nul
timeout /t 3 /nobreak >nul

:: Start SuperNova Bridge
echo [%time%] Starting SuperNova Bridge (Port 5000)...
start "SuperNova Bridge" cmd /c "cd /d backend && set SUPERNOVA_PORT=5000 && set PYTHONIOENCODING=utf-8 && python supernova_bridge.py > ../logs/supernova_bridge_%timestamp%.log 2>&1"
timeout /t 3 /nobreak >nul

:: Start Nova Trader
echo [%time%] Starting Nova Trader (Port 8001)...
start "Nova Trader" cmd /c "set PYTHONIOENCODING=utf-8 && python -m nova_trader.main --host localhost --port 8001 > logs/nova_trader_%timestamp%.log 2>&1"
timeout /t 5 /nobreak >nul

:: Start ML Predictor Service
echo [%time%] Starting ML Predictor Service (Port 8003)...
start "ML Predictor" cmd /c "cd /d backend/ml-predictor && set PYTHONIOENCODING=utf-8 && python predictor_service.py > ../../logs/ml_predictor_%timestamp%.log 2>&1"
timeout /t 5 /nobreak >nul

:: Start Desktop UI
echo [%time%] Starting NovaSignal Desktop UI...
start "NovaSignal Desktop" cmd /c "cd /d frontend/desktop-ui && dotnet run --configuration Release > ../../logs/desktop_ui_%timestamp%.log 2>&1"

echo.
echo ===============================================
echo All services starting up...
echo.
echo Services:
echo  - SuperNova Bridge: http://localhost:5000
echo  - Nova Trader:      http://localhost:8001  
echo  - ML Predictor:     http://localhost:8003
echo  - Desktop UI:       Starting...
echo.
echo Log files in: logs/
echo.
echo Press any key to view service status...
pause >nul

:: Check service status
echo.
echo ===============================================
echo Service Status Check:
echo ===============================================

:: Check SuperNova Bridge
echo Checking SuperNova Bridge (Port 5000)...
curl -s --connect-timeout 3 http://localhost:5000/health >nul 2>&1
if %errorlevel% equ 0 (
    echo  ✓ SuperNova Bridge: RUNNING
) else (
    echo  ✗ SuperNova Bridge: NOT RESPONDING
)

:: Check Nova Trader  
echo Checking Nova Trader (Port 8001)...
curl -s --connect-timeout 3 http://localhost:8001/api/health >nul 2>&1
if %errorlevel% equ 0 (
    echo  ✓ Nova Trader: RUNNING
) else (
    echo  ✗ Nova Trader: NOT RESPONDING
)

:: Check ML Predictor
echo Checking ML Predictor (Port 8003)...
curl -s --connect-timeout 3 http://localhost:8003/health >nul 2>&1
if %errorlevel% equ 0 (
    echo  ✓ ML Predictor: RUNNING
) else (
    echo  ✗ ML Predictor: NOT RESPONDING
)

:: Check Desktop UI Process
tasklist /fi "imagename eq NovaSignalDesktop.exe" 2>nul | find /i "NovaSignalDesktop.exe" >nul 2>&1
if %errorlevel% equ 0 (
    echo  ✓ Desktop UI: RUNNING
) else (
    echo  ✗ Desktop UI: NOT RUNNING
)

echo.
echo ===============================================
echo NovaSignal Suite Launch Complete!
echo.
echo The Desktop UI should open automatically.
echo All services are running in background windows.
echo.
echo To stop all services, run: stop_nova_suite.bat
echo ===============================================
echo.
pause