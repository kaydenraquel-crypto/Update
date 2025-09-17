# NovaSignal Desktop Suite Launch Instructions

## Quick Start (One-Click Launch)

### Option 1: Batch Script (Recommended for Windows)
**Double-click:** `launch_nova_suite.bat`

### Option 2: PowerShell Script (Advanced Features)
**Right-click and "Run with PowerShell":** `launch_nova_suite.ps1`

## What Gets Started

The launch script automatically starts all components in the correct order:

1. **SuperNova Bridge** (Port 5000)
   - AI/ML bridge service
   - Status: http://localhost:5000/health

2. **Nova Trader** (Port 8001) 
   - Nautilus-based trading engine
   - Status: http://localhost:8001/api/health

3. **ML Predictor Service** (Port 8003)
   - PyTorch-powered price prediction
   - Status: http://localhost:8003/health

4. **NovaSignal Desktop UI**
   - Main WPF application with real-time status

## Stopping the Suite

### Option 1: Batch Script
**Double-click:** `stop_nova_suite.bat`

### Option 2: PowerShell Script
**Right-click and "Run with PowerShell":** `stop_nova_suite.ps1`

## Features

✅ **Automatic startup sequencing** - Services start in the correct dependency order  
✅ **Health checking** - Verifies each service is running before proceeding  
✅ **Conflict resolution** - Automatically stops existing processes  
✅ **Logging** - All services log to `logs/` directory with timestamps  
✅ **Status verification** - Shows which services started successfully  
✅ **Clean shutdown** - Properly stops all components  

## Troubleshooting

### If a service fails to start:
1. Check the log files in the `logs/` directory
2. Ensure all dependencies are installed:
   - Python 3.8+
   - .NET 8.0+
   - PyTorch and ML dependencies (`pip install -r backend/ml-predictor/requirements.txt`)

### If ports are in use:
The launch script will attempt to stop conflicting processes, but you may need to manually close applications using ports 5000, 8001, or 8003.

### Manual service testing:
You can test individual services by running:
```bash
# SuperNova Bridge
cd backend && python supernova_bridge.py

# Nova Trader  
python -m nova_trader.main --host localhost --port 8001

# ML Predictor
cd backend/ml-predictor && python predictor_service.py

# Desktop UI
cd frontend/desktop-ui && dotnet run
```

## Service URLs

Once running, you can check service status at:
- SuperNova Bridge: http://localhost:5000/health
- Nova Trader: http://localhost:8001/api/health  
- ML Predictor: http://localhost:8003/health

The Desktop UI will show real-time status indicators for all services.

## Requirements

- Windows 10/11
- Python 3.8+ with required packages
- .NET 8.0 SDK
- Internet connection (for market data)

Enjoy your NovaSignal Desktop Suite! 🚀