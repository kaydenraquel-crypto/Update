@echo off
echo ================================================================
echo   * NOVA TRADER - AI-Powered Algorithmic Trading Platform *
echo   Built on Nautilus Trader Foundation
echo   Version 0.1.0 - Development Mode
echo ================================================================
echo.

cd /d "%~dp0"
python -m nova_trader.main --host localhost --port 8000

pause