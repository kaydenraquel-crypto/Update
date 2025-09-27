# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

NovaSignal Desktop is a **trading assistant for everyday traders** - designed to level the playing field so average people can navigate stock and crypto markets with confidence. The application helps users who lack professional trading experience by:

- **SuperNova AI Assistant**: Recognizes buy/sell opportunities and explains market conditions
- **Strategy Development & Backtesting**: Creates and tests trading strategies on historical data
- **Advanced Charting**: Comprehensive technical analysis with extensive indicator library
- **Real-time Market Data**: Live price feeds and market analysis
- **Educational Guidance**: Transforms gut-feeling trades into informed decisions

**Core Components:**
- **SuperNova AI**: Multi-tier LLM system (Claude + FinGPT) for trading recommendations
- **NautilusTrader Backend**: High-performance trading engine with market data integration
- **Rich Desktop UI**: Professional charting with TradingView LightWeight Charts integration
- **Strategy Engine**: Backtesting and strategy validation tools

## Build & Run Commands

### Desktop Application
```bash
# Build the C# WPF application
dotnet build frontend/desktop-ui/ --configuration Release

# Launch with batch script (recommended)
launch_updated_app.bat

# Debug launch with console output
console_launch.bat
```

### Agents Platform (NovaSuite)
Status: scaffolding in progress (no standalone agents/ project yet).

- Agents live under NovaSuite (desktop UI). NovaVault is only the secure API manager.
- Planned components: Agent Host (in-proc), Token Register (check-in/check-out, TTL), community logs/artifacts.
- Initial agent target: BacktesterAgent (in-proc, charts and metrics artifacts). PaperTradeBotAgent will follow.

No standalone build/run commands yet; agents will be launched from the NovaSuite UI.

### Python Components
```bash
# Install ML predictor dependencies
pip install -r backend/ml-predictor/requirements.txt

# Install NovaVault dependencies
pip install -r novavault/requirements.txt

# Run SuperNova bridge
python backend/supernova_bridge.py

# Launch NovaVault (secure storage)
launch_novavault.bat
```

### NovaVault (Secure API Manager)
- Secure storage with Windows DPAPI and optional master password entropy.
- Profiles (switchable), import/export (.nvvault AES-GCM), environment variable injection.
- Windows Credential Manager + Windows Hello unlock (best-effort) for master entropy.
- Provider-aware helpers: quick env import, offline checks, deep online validations (minimal test requests).
- Backend launchers: start/stop SuperNova Bridge and Nautilus Runner with vault env injection and live logs.

### Testing
```bash
# Run C# agent tests
dotnet test agents/tests/NovaAgentIntegrationTests.cs

# Run Python API tests
python backend/test_api_live.py

# Claude integration tests
python claude_test_final.py
```

## Architecture Deep Dive

### SuperNova AI Assistant (Core Feature)
The heart of NovaSignal is SuperNova - an intelligent trading assistant that democratizes professional-level market analysis:

**Multi-Tier AI Architecture** (`backend/supernova_bridge.py`):
1. **Claude-Enhanced** (Primary): Claude Sonnet 4 for sophisticated financial analysis
2. **Enhanced SuperNova** (Fallback): Claude + Remote FinGPT coordination  
3. **Dual-LLM** (Fallback): Preprocessor LLM → FinGPT → Formatter LLM
4. **Standard** (Final): Direct FinGPT integration

**SuperNova Capabilities:**
- **Market Analysis**: Interprets complex market conditions in plain English
- **Opportunity Recognition**: Identifies buy/sell signals with clear reasoning
- **Strategy Development**: Creates custom strategies based on user goals and risk tolerance
- **Backtesting Engine**: Tests strategies against historical data to validate effectiveness
- **Educational Explanations**: Teaches users about technical indicators and market patterns

### Trading Strategy System
Built-in strategies for users to learn from and customize:
- **Technical Indicators**: Moving averages, RSI, MACD, Bollinger Bands
- **Risk Management**: Stop-loss automation, position sizing, portfolio limits
- **Performance Tracking**: Win rates, P&L analysis, Sharpe ratios
- **Strategy Validation**: Backtesting with success rate analysis

*Note: The multi-agent system in `/agents/` was developed for development team coordination and can potentially be repurposed for advanced strategy automation.*

### Advanced Charting & Technical Analysis
Comprehensive charting system for informed decision-making:

**Chart Libraries (current state):**
- **Lightweight Charts (via ChartNova/WebView2)**: Primary in-app charts (price, volume, RSI, MACD) rendered using TradingView Lightweight Charts.
- **Comprehensive Technical Indicators**: 25+ indicators including SMA, EMA, RSI, MACD, Bollinger Bands, Stochastic, ADX, ATR, OBV, MFI, Ichimoku, VWAP, Supertrend, Keltner Channels.
- **Interactive Overlays**: Strategy signals, support/resistance levels, trend analysis.

**Indicator Library:**
- **Skender.Stock.Indicators**: Used for technical indicator calculations.

**Technical Indicators** (Extensive Library):
- **Trend**: Moving averages (SMA, EMA), MACD, Parabolic SAR
- **Momentum**: RSI, Stochastic, Williams %R, ROC
- **Volatility**: Bollinger Bands, ATR, Keltner Channels
- **Volume**: OBV, Volume Profile, Accumulation/Distribution
- **Custom Indicators**: User-defined formulas and combinations

*Currently implementing comprehensive indicator support with TradingView LightWeight Charts for professional-grade visualization and performance.*

### Communication Architecture
- **NautilusTrader**: Real-time market data feeds and trade execution
- **Redis**: Caching and message coordination
- **WebSocket/gRPC**: Live chart updates and market events
- **FastAPI**: SuperNova AI API endpoints

## Development Workflows

### Adding New Technical Indicators
1. Implement indicator logic in appropriate strategy agent (e.g., `agents/strategies/RSIAgent.cs`)
2. Add charting integration using TradingView LightWeight Charts API
3. Connect to real-time data feeds through NautilusTrader
4. Add SuperNova AI interpretation for the indicator
5. Include in backtesting framework for strategy validation

*Note: Desktop and web now share the same engine: TradingView Lightweight Charts (ChartNova integration).* 

### Extending SuperNova AI Capabilities
1. Add new analysis functions to `backend/supernova_bridge.py`
2. Implement prompt engineering for specific trading scenarios
3. Add educational explanations for new market concepts
4. Connect to additional data sources (news, sentiment, etc.)
5. Test with various market conditions and asset classes

### SuperNova Integration Testing
```bash
# Test live API integration
python backend/test_api_live.py

# Debug FinGPT authentication
python debug_fingpt_auth.py

# Claude sync testing
python claude_sync_test.py
```

### Strategy Development & Backtesting
Key workflow for creating profitable strategies:

1. **Strategy Creation**: SuperNova suggests strategies based on market conditions
2. **Parameter Optimization**: Fine-tune indicator settings and risk parameters  
3. **Historical Backtesting**: Test against months/years of historical data
4. **Performance Analysis**: Win rate, drawdown, Sharpe ratio validation
5. **Paper Trading**: Live testing without real money risk
6. **Educational Feedback**: SuperNova explains why strategies succeed or fail

## Critical Files & Entry Points

### Main Entry Points
- `MainWindow.xaml.cs`: Primary trading interface with charts and SuperNova integration
- `backend/supernova_bridge.py`: SuperNova AI assistant API service
- `agents/strategies/`: Technical indicator implementations (RSI, MACD, etc.)
- `novavault/novavault.py`: Secure credential and API key management

### Configuration Files
- `novavault/config.json`: Secure storage configuration
- `.env.template`: Environment variable template
- `backend/ml-predictor/requirements.txt`: ML dependencies

### Key Architecture Files  
- `backend/supernova_bridge.py`: SuperNova AI assistant implementation
- `agents/strategies/`: Technical indicator and strategy implementations
- `backend/nautilus/`: NautilusTrader integration for market data
- `frontend/desktop-ui/`: WPF charting interface and user interactions

## Environment Setup

### Required Environment Variables
```bash
CLAUDE_API_KEY=your_claude_key
REMOTE_FINGPT_URL=http://localhost:8003
FINGPT_API_KEY=optional_fingpt_key
```

### Dependencies
- **.NET 8.0**: For C# agent system and desktop UI
- **Python 3.8+**: For ML predictor and bridge services
- **Redis**: For token coordination and message bus
- **PostgreSQL**: Optional for Nautilus persistence

### Hardware Recommendations
- **GPU**: For local FinGPT models (optional, falls back to CPU)
- **RAM**: 16GB+ for multiple agents and ML models
- **Storage**: SSD recommended for Redis persistence

## User-Focused Design Philosophy

**Democratizing Trading**: The entire system is designed to help everyday people make informed trading decisions:

- **Plain English Explanations**: SuperNova translates complex market data into understandable insights
- **Learning-Focused**: Each recommendation includes educational context about why it matters
- **Risk Awareness**: Built-in risk management teaches users about position sizing and stop-losses
- **Strategy Validation**: Backtesting shows users which approaches actually work historically
- **Progressive Complexity**: Users start simple and gradually learn advanced concepts

**SuperNova's Role**: Acts as a patient, knowledgeable trading mentor that's available 24/7 to help users navigate market uncertainty with data-driven confidence instead of emotional reactions.
