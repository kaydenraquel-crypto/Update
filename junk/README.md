# NovaSignal Desktop - Multi-Agent Trading System

A high-performance algorithmic trading platform built with NautilusTrader backend and C# desktop UI, featuring a sophisticated multi-agent workflow system with token-based file coordination.

## Architecture Overview

### Core Components

1. **Backend (NautilusTrader)** - High-performance trading engine
   - Rust core with Python bindings
   - Event-driven architecture with ports & adapters pattern
   - Redis/PostgreSQL integration for caching and message bus

2. **Frontend (C# WPF Desktop)** - Real-time trading interface
  - TradingView Lightweight Charts (via ChartNova) for advanced charting
   - WebSocket/gRPC integration with Nautilus events
   - Real-time overlays for signals, indicators, and analytics

3. **SuperNova Bridge** - AI-Trading coordination layer
   - Consumes Nautilus message bus topics (market data, positions)
   - Publishes trading intents (ORDER/AMEND/CANCEL or advice)
   - Redis-based communication between services

4. **Multi-Agent System** - Workflow coordination with token management
   - **Supervisors**: High-level coordination and decision making
   - **Subagents**: Specialized task execution (analysis, trading, monitoring)
   - **Register Subagent**: Token management for file access coordination
   - **Community Logs**: Centralized logging of all agent activities and changes

### Directory Structure

```
NovaSignal-Desktop/
├── backend/
│   ├── nautilus/          # NautilusTrader configuration and adapters
│   └── supernova-bridge/  # Bridge service between AI and trading engine
├── frontend/
│   └── desktop-ui/        # C# WPF application with charting
├── agents/
│   ├── supervisors/       # High-level agent coordinators
│   ├── subagents/         # Specialized execution agents
│   ├── register/          # Token management system
│   └── community-logs/    # Activity and change logging
├── config/                # Configuration files
├── docs/                  # Documentation
├── scripts/               # Utility scripts
└── tests/                 # Test suites
```

## Features

- **High Performance**: Rust-powered NautilusTrader engine with microsecond latency
- **Multi-Venue Support**: Modular adapters for equities, FX, crypto markets
- **Advanced Charting**: Interactive visualizations with technical indicators
- **AI Integration**: Multi-agent system with sophisticated coordination
- **Token-Based Coordination**: Prevents file conflicts in multi-agent workflows
- **Real-time Analytics**: Live market data processing and signal generation
- **Scalable Architecture**: Clean separation of concerns for easy maintenance

## Getting Started

See individual component documentation:
- [Backend Setup](backend/README.md)
- [Frontend Setup](frontend/README.md)  
- [Agent System Setup](agents/README.md)

## License

[Add your license information here]
