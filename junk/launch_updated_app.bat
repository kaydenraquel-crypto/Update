@echo off
echo Stopping any running NovaSignal Desktop instances...
taskkill /f /im "NovaSignalDesktop.exe" 2>nul

echo Building latest version...
dotnet build frontend/desktop-ui/ --configuration Release

echo Launching updated NovaSignal Desktop...
start "" "frontend\desktop-ui\bin\Release\net8.0-windows\NovaSignalDesktop.exe"

echo NovaSignal Desktop launched successfully!
timeout /t 3
