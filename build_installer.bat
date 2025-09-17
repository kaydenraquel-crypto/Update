@echo off
setlocal enabledelayedexpansion

echo ==================================================
echo NovaSignal Desktop - Build and Package Installer
echo ==================================================

REM Set version from version.json
set VERSION=1.0.0
set BUILD_DIR=build
set RELEASE_DIR=release
set PACKAGE_DIR=package

echo.
echo [1/8] Cleaning previous builds...
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
if exist "%RELEASE_DIR%" rmdir /s /q "%RELEASE_DIR%"
if exist "%PACKAGE_DIR%" rmdir /s /q "%PACKAGE_DIR%"

mkdir "%BUILD_DIR%"
mkdir "%RELEASE_DIR%"
mkdir "%PACKAGE_DIR%"

echo.
echo [2/8] Building NovaSignal Launcher...
cd launcher
dotnet restore
dotnet publish -c Release -r win-x64 --self-contained true -p:PublishSingleFile=true -o "../%BUILD_DIR%/launcher"
if !errorlevel! neq 0 (
    echo ERROR: Failed to build launcher
    pause
    exit /b 1
)
cd ..

echo.
echo [3/8] Building Desktop Application...
cd frontend/desktop-ui
dotnet restore
dotnet publish -c Release -r win-x64 --self-contained true -o "../../%BUILD_DIR%/frontend/desktop-ui"
if !errorlevel! neq 0 (
    echo ERROR: Failed to build desktop application
    pause
    exit /b 1
)
cd ../..

echo.
echo [4/8] Building Web Application...
cd webapp
call npm install
call npm run build
if !errorlevel! neq 0 (
    echo ERROR: Failed to build web application
    pause
    exit /b 1
)
cd ..

echo.
echo [5/8] Copying essential files...

REM Copy main launcher
copy "%BUILD_DIR%\launcher\NovaSignalLauncher.exe" "%PACKAGE_DIR%\NovaSignal.exe"

REM Copy desktop app
mkdir "%PACKAGE_DIR%\frontend\desktop-ui"
xcopy "%BUILD_DIR%\frontend\desktop-ui\*" "%PACKAGE_DIR%\frontend\desktop-ui\" /E /Y

REM Copy web app build
mkdir "%PACKAGE_DIR%\webapp"
xcopy "webapp\dist\*" "%PACKAGE_DIR%\webapp\" /E /Y
xcopy "webapp\package.json" "%PACKAGE_DIR%\webapp\" /Y
xcopy "webapp\server.js" "%PACKAGE_DIR%\webapp\" /Y

REM Copy Python backend
mkdir "%PACKAGE_DIR%\backend"
xcopy "backend\*.py" "%PACKAGE_DIR%\backend\" /Y

REM Copy Nova Trader
mkdir "%PACKAGE_DIR%\nova_trader"
xcopy "nova_trader\*" "%PACKAGE_DIR%\nova_trader\" /E /Y

REM Copy SuperNova
mkdir "%PACKAGE_DIR%\supernova"
xcopy "supernova\*" "%PACKAGE_DIR%\supernova\" /E /Y

REM Copy configuration files
copy "version.json" "%PACKAGE_DIR%\"
copy ".env.template" "%PACKAGE_DIR%\"
copy "requirements.txt" "%PACKAGE_DIR%\"

REM Copy ChartNova assets
mkdir "%PACKAGE_DIR%\frontend\desktop-ui\ChartNova"
xcopy "frontend\desktop-ui\ChartNova\*" "%PACKAGE_DIR%\frontend\desktop-ui\ChartNova\" /E /Y

echo.
echo [6/8] Creating installation scripts...

REM Create installation script
(
echo @echo off
echo echo Installing NovaSignal Desktop...
echo.
echo REM Install Python dependencies
echo echo Installing Python dependencies...
echo pip install -r requirements.txt
echo.
echo REM Install Node.js dependencies for webapp
echo echo Installing Node.js dependencies...
echo cd webapp
echo npm install --production
echo cd ..
echo.
echo REM Create desktop shortcut
echo echo Creating desktop shortcut...
echo powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut([Environment]::GetFolderPath('Desktop'^ + '\NovaSignal Desktop.lnk'^); $Shortcut.TargetPath = '%cd%\NovaSignal.exe'; $Shortcut.Save(^)"
echo.
echo echo Installation complete!
echo echo You can now run NovaSignal.exe or use the desktop shortcut.
echo pause
) > "%PACKAGE_DIR%\install.bat"

REM Create uninstaller
(
echo @echo off
echo echo Uninstalling NovaSignal Desktop...
echo.
echo REM Remove desktop shortcut
echo del "%USERPROFILE%\Desktop\NovaSignal Desktop.lnk" 2^>nul
echo.
echo REM Remove registry entries
echo reg delete "HKCU\SOFTWARE\NovaSignal" /f 2^>nul
echo.
echo echo Uninstallation complete!
echo echo You can manually delete this folder if desired.
echo pause
) > "%PACKAGE_DIR%\uninstall.bat"

echo.
echo [7/8] Creating documentation...

REM Create README
(
echo # NovaSignal Desktop v%VERSION%
echo.
echo ## Quick Start
echo 1. Run `install.bat` to set up dependencies
echo 2. Launch `NovaSignal.exe` to start the application
echo 3. Choose between Desktop or Web interface
echo.
echo ## System Requirements
echo - Windows 10/11 x64
echo - .NET 8.0 Runtime ^(included^)
echo - Python 3.8+ ^(for backend services^)
echo - Node.js 16+ ^(for web interface^)
echo.
echo ## Features
echo - Real-time market data and charting
echo - AI-powered trading insights with SuperNova
echo - Desktop and web interfaces
echo - Automatic updates via Google Drive
echo.
echo ## Getting Started
echo.
echo ### API Keys Setup
echo 1. Copy `.env.template` to `.env.local`
echo 2. Add your API keys:
echo    - OPENAI_API_KEY=your_openai_key
echo    - ANTHROPIC_API_KEY=your_anthropic_key
echo.
echo ### First Launch
echo 1. Run NovaSignal.exe
echo 2. Choose your preferred interface
echo 3. Configure settings as needed
echo.
echo ## Update System
echo The application checks for updates automatically using Google Drive.
echo To publish updates:
echo 1. Build new version with this script
echo 2. Upload package.zip to Google Drive
echo 3. Update version.json with new file ID
echo 4. Share the file publicly
echo.
echo ## Support
echo For issues or questions, check the logs in:
echo %LOCALAPPDATA%\NovaSignal\Logs\
) > "%PACKAGE_DIR%\README.md"

echo.
echo [8/8] Creating final package...

REM Create the update package
cd "%PACKAGE_DIR%"
powershell -Command "Compress-Archive -Path * -DestinationPath '../%RELEASE_DIR%/NovaSignal-Desktop-v%VERSION%.zip' -Force"
cd ..

REM Create installer package with launcher only
mkdir "%RELEASE_DIR%\installer"
copy "%PACKAGE_DIR%\NovaSignal.exe" "%RELEASE_DIR%\installer\"
copy "%PACKAGE_DIR%\version.json" "%RELEASE_DIR%\installer\"
copy "%PACKAGE_DIR%\README.md" "%RELEASE_DIR%\installer\"
copy "%PACKAGE_DIR%\install.bat" "%RELEASE_DIR%\installer\"

echo.
echo ========================================
echo Build Complete!
echo ========================================
echo.
echo Files created:
echo   Installer: %RELEASE_DIR%\installer\
echo   Full Package: %RELEASE_DIR%\NovaSignal-Desktop-v%VERSION%.zip
echo.
echo Google Drive Setup:
echo 1. Upload NovaSignal-Desktop-v%VERSION%.zip to Google Drive
echo 2. Share with "Anyone with link can view"
echo 3. Copy the file ID from the share link
echo 4. Update version.json with the file ID
echo 5. Upload updated version.json to Google Drive
echo.
echo Ready for distribution!
echo.
pause