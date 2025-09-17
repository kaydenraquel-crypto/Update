@echo off
title Nova Trader
echo Starting Nova Trader on port 8001...
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
python -m nova_trader.main --host localhost --port 8001
pause