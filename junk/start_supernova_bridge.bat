@echo off
title SuperNova Bridge
echo Starting SuperNova Bridge on port 5000...
cd /d "%~dp0backend"
set SUPERNOVA_PORT=5000
set PYTHONIOENCODING=utf-8
python supernova_bridge.py
pause