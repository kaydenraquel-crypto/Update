@echo off
cd /d "C:\Users\Nova_\PROJECTS\API_Manager\API_Manager"
if exist "novavault.py" (
    echo Launching NovaVault...
    start pythonw novavault.py
) else (
    echo NovaVault script not found!
    pause
)
