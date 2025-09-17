# NovaSignal Desktop - Simple Startup Guide

## 🚀 How to Start the NovaSignal Suite

I've created individual scripts to start each service separately. This is more reliable than the complex launcher.

### Start Order (Recommended):

1. **Double-click: `start_supernova_bridge.bat`** 
   - Starts SuperNova Bridge on port 5000
   - Wait for "Uvicorn running on http://0.0.0.0:5000"

2. **Double-click: `start_nova_trader.bat`**
   - Starts Nova Trader on port 8001  
   - Wait for "Uvicorn running on http://localhost:8001"

3. **Double-click: `start_ml_predictor.bat`**
   - Starts ML Predictor on port 8003
   - Wait for "Uvicorn running on http://0.0.0.0:8003"

4. **Double-click: `start_desktop_ui.bat`**
   - Starts the main desktop application
   - The status dots should turn green as services connect

### 🛑 To Stop Everything:
**Double-click: `stop_all_services.bat`**

### 🔧 Troubleshooting:

**If you see red status dots:**
- Make sure you started the services in order (1-2-3-4)
- Wait a few seconds for connections to establish
- In Nova Trader tab, click "Start Engine" to fully initialize it

**If a service fails to start:**
- Close its window and try again
- Check if the port is already in use
- Run `stop_all_services.bat` first, then restart

### 📍 Service URLs:
- SuperNova Bridge: http://localhost:5000/health
- Nova Trader: http://localhost:8001/api/health
- ML Predictor: http://localhost:8003/health

The individual scripts are much simpler and more reliable than the complex launcher!