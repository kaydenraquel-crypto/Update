@echo off
title NovaSignal Desktop UI
echo Starting NovaSignal Desktop UI...
cd /d "%~dp0frontend\desktop-ui"
dotnet run --configuration Release
pause