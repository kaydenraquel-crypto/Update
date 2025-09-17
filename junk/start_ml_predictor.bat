@echo off
title ML Predictor
echo Starting ML Predictor on port 8003...
cd /d "%~dp0backend\ml-predictor"
set PYTHONIOENCODING=utf-8
python predictor_service.py
pause