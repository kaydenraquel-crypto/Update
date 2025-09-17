@echo off
echo Starting NovaSignal Desktop with error handling...
cd /d "C:\Users\Nova_\PROJECTS\NovaSignal-Desktop\frontend\desktop-ui\bin\Debug\net8.0-windows"

echo Checking if executable exists...
if exist "NovaSignalDesktop.exe" (
    echo Found NovaSignalDesktop.exe
    echo Launching application...
    start /wait "" "NovaSignalDesktop.exe"
    echo Application exit code: %ERRORLEVEL%
) else (
    echo NovaSignalDesktop.exe not found in Debug folder!
    echo Trying Release folder...
    cd /d "C:\Users\Nova_\PROJECTS\NovaSignal-Desktop\frontend\desktop-ui\bin\Release\net8.0-windows"
    if exist "NovaSignalDesktop.exe" (
        echo Found NovaSignalDesktop.exe in Release folder
        start /wait "" "NovaSignalDesktop.exe"
        echo Application exit code: %ERRORLEVEL%
    ) else (
        echo NovaSignalDesktop.exe not found anywhere!
    )
)

echo.
echo Press any key to exit...
pause
