@echo off
echo Starting NovaSignal Desktop with console output...
cd /d "C:\Users\Nova_\PROJECTS\NovaSignal-Desktop\frontend\desktop-ui\bin\Release\net8.0-windows"

echo Current directory: %CD%
echo Starting application...
NovaSignalDesktop.exe
echo Application terminated with exit code: %ERRORLEVEL%

echo.
echo Let's try with dotnet exec...
dotnet exec NovaSignalDesktop.dll
echo Dotnet exec exit code: %ERRORLEVEL%

pause
