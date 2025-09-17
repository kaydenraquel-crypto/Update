# Nova Trader

**AI-Powered Algorithmic Trading Platform**

Nova Trader is a cutting-edge algorithmic trading platform built on the Nautilus Trader foundation, featuring seamless integration with SuperNova AI and the NovaSignal ecosystem.

## Features

- **Nautilus Trader Foundation**: High-performance trading engine capable of processing 5M+ ticks/second
- **SuperNova AI Integration**: Advanced AI-powered trading strategies and market analysis  
- **NovaVault Integration**: Secure API key management and credential storage
- **Modern Web Interface**: Real-time dashboard with WebSocket support
- **Risk Management**: Comprehensive position sizing and loss protection
- **Paper Trading**: Safe testing environment for strategy development
- **Multi-Exchange Support**: Connect to major cryptocurrency and traditional exchanges

## Quick Start

### Launch Nova Trader

1. **Use the launcher script**:
   ```bash
   ../launch_nova_trader.bat
   ```

2. **Or run directly**:
   ```bash
   python -m nova_trader.main
   ```

3. **Access the web interface**:
   Open your browser and navigate to `http://localhost:8000`

## API Endpoints

- `GET /api/status` - Get engine status
- `GET /api/health` - Health check
- `POST /api/start` - Start trading engine
- `POST /api/stop` - Stop trading engine
- `GET /api/config` - Get configuration
- `WS /ws` - WebSocket for real-time updates

## Status

**Version**: 0.1.0 - Development Mode
**Status**: ✅ Core functionality complete and running

### Current Components

- ✅ Nova Engine - Core orchestration
- ✅ Nautilus Integration - Trading foundation  
- ✅ Web Interface - Modern dashboard with controls
- ✅ API Layer - REST and WebSocket support
- ✅ Configuration System - Flexible settings
- ✅ Logging System - Enhanced output
- ✅ Risk Management - Position and loss limits
- 🔄 SuperNova AI - Integration in progress
- 🔄 NovaVault - Security integration in progress

**Ready to trade the future!**