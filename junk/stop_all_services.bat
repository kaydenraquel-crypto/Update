@echo off
title Stop All Services
echo Stopping all NovaSignal services...

echo Stopping Python processes...
taskkill /f /im python.exe 2>nul

echo Stopping .NET processes...
taskkill /f /im dotnet.exe 2>nul

echo Stopping Desktop UI...
taskkill /f /im NovaSignalDesktop.exe 2>nul

echo.
echo All services stopped.
timeout /t 3 /nobreak >nul