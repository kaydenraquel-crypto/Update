@echo off
echo ===============================================
echo    NovaSignal Desktop Suite Stopper
echo ===============================================
echo.

:: Set window title
title NovaSignal Suite Stopper

echo [%time%] Stopping NovaSignal Desktop Suite...
echo.

:: Stop Desktop UI
echo [%time%] Stopping Desktop UI...
taskkill /f /im "NovaSignalDesktop.exe" 2>nul
if %errorlevel% equ 0 (
    echo  ✓ Desktop UI stopped
) else (
    echo  - Desktop UI was not running
)

:: Stop Python services (all python processes)
echo [%time%] Stopping Python services...
taskkill /f /im "python.exe" 2>nul
if %errorlevel% equ 0 (
    echo  ✓ Python services stopped
) else (
    echo  - No Python services were running
)

:: Stop dotnet processes
echo [%time%] Stopping .NET processes...
taskkill /f /im "dotnet.exe" 2>nul
if %errorlevel% equ 0 (
    echo  ✓ .NET processes stopped
) else (
    echo  - No .NET processes were running
)

:: Wait a moment for cleanup
timeout /t 2 /nobreak >nul

echo.
echo ===============================================
echo Service Status Check:
echo ===============================================

:: Check if services are actually stopped
curl -s --connect-timeout 1 http://localhost:5000/health >nul 2>&1
if %errorlevel% neq 0 (
    echo  ✓ SuperNova Bridge: STOPPED
) else (
    echo  ⚠ SuperNova Bridge: STILL RUNNING
)

curl -s --connect-timeout 1 http://localhost:8001/api/health >nul 2>&1
if %errorlevel% neq 0 (
    echo  ✓ Nova Trader: STOPPED
) else (
    echo  ⚠ Nova Trader: STILL RUNNING
)

curl -s --connect-timeout 1 http://localhost:8003/health >nul 2>&1
if %errorlevel% neq 0 (
    echo  ✓ ML Predictor: STOPPED
) else (
    echo  ⚠ ML Predictor: STILL RUNNING
)

tasklist /fi "imagename eq NovaSignalDesktop.exe" 2>nul | find /i "NovaSignalDesktop.exe" >nul 2>&1
if %errorlevel% neq 0 (
    echo  ✓ Desktop UI: STOPPED
) else (
    echo  ⚠ Desktop UI: STILL RUNNING
)

echo.
echo ===============================================
echo NovaSignal Suite Stop Complete!
echo ===============================================
echo.
pause