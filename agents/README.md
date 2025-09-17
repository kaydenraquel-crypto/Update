# NovaAgent Multi-Agent Trading System

A sophisticated multi-agent architecture for automated trading with advanced risk management, strategy coordination, and real-time monitoring capabilities.

## 🏗️ Architecture Overview

### Core Components

1. **BaseAgent** - Abstract base class providing:
   - Lifecycle management (Start/Stop/Pause/Resume)
   - Performance tracking and metrics
   - Event-driven communication
   - Risk management controls
   - Configurable parameters

2. **AgentManager** - Central coordinator handling:
   - Agent registration and lifecycle
   - System-wide event management
   - Trade signal processing
   - Performance aggregation
   - Emergency controls

3. **AgentTypes** - Supporting enums and data structures:
   - Agent status and type definitions
   - Trade signals and actions
   - Event arguments and metrics

## 🤖 Available Agents

### Strategy Agents

#### MovingAverageAgent
- **Purpose**: Dual moving average crossover strategy
- **Features**: 
  - Configurable fast/slow MA periods
  - Real-time price simulation
  - Position management
  - Performance tracking
- **Parameters**:
  - `FastPeriod`: Fast MA period (default: 10)
  - `SlowPeriod`: Slow MA period (default: 20)
  - `PositionSize`: Trade size (default: 100)
  - `UpdateIntervalMs`: Update frequency (default: 5000)
  - `Symbol`: Trading symbol (default: "AAPL")

### Risk Management Agents

#### RiskManagerAgent
- **Purpose**: Portfolio risk monitoring and position management
- **Features**:
  - Portfolio risk limits enforcement
  - Stop-loss management
  - Position size controls
  - Emergency stop mechanisms
  - Real-time risk metrics
- **Parameters**:
  - `MaxPortfolioRisk`: Max portfolio risk (default: 2%)
  - `MaxPositionSize`: Max position size (default: 10%)
  - `StopLossPercent`: Stop loss threshold (default: 2%)
  - `MaxDailyLoss`: Max daily loss (default: 5%)
  - `MonitoringIntervalMs`: Monitoring frequency (default: 3000)

## 🚀 Quick Start

### Running the Demo

1. Navigate to the agents directory
2. Run the demo application:

```csharp
var demo = new NovaAgentDemo();
await demo.RunDemoAsync();
```

The demo will:
- Initialize a Moving Average strategy agent
- Initialize a Risk Manager agent
- Start both agents
- Run a 30-second live demonstration
- Display real-time metrics and trade signals
- Generate a final performance report

### Example Output

```
=== NovaAgent Multi-Agent Trading System Demo ===

Initializing agents...
✓ Registered 2 agents

🚀 SYSTEM: Starting all agents
ℹ️ [Moving Average Agent] Starting Moving Average Agent for AAPL
ℹ️ [Risk Manager Agent] Starting Risk Manager Agent
✅ SYSTEM: All agents started
✓ System started with 2 active agents

[14:30:15] === System Status ===
Active Agents: 2/2
Total P&L: $0.00
Daily P&L: $0.00
Total Trades: 0
Portfolio Value: $100,000.00
Risk Ratio: 0.00%
MA Strategy - Price: $151.23, Fast MA: $150.45, Slow MA: $149.87
Position: NONE

📈 TRADE SIGNAL: Buy 200 AAPL @ $151.23
   Reason: Bullish crossover: Fast MA (150.65) > Slow MA (149.87)
   Agent: Moving Average Agent

📊 Moving Average Agent Performance: P&L=$23.45, Trades=1, Win Rate=100.0%
```

## 🎛️ Configuration

### Agent Parameters

All agents support dynamic parameter updates:

```csharp
var parameters = new Dictionary<string, object>
{
    ["FastPeriod"] = 8,
    ["SlowPeriod"] = 21,
    ["PositionSize"] = 150.0
};

agent.UpdateParameters(parameters);
```

### Risk Controls

Built-in risk management features:
- **Position Limits**: Maximum position size controls
- **Stop Losses**: Automatic stop-loss triggers
- **Daily Limits**: Maximum daily loss protection
- **Emergency Stops**: System-wide position closure
- **Risk Events**: Comprehensive risk event logging

## 📊 Monitoring & Events

### Event Types

- **Agent Status Changes**: Start/Stop/Error states
- **Trade Signals**: Buy/Sell/Close signals with reasoning
- **Performance Updates**: P&L, win rates, trade counts
- **Risk Events**: Risk violations and warnings
- **System Events**: System-wide status changes

### Real-time Metrics

- Portfolio value and P&L tracking
- Agent performance metrics
- Risk exposure ratios
- Trade execution statistics
- Win/loss ratios and Sharpe ratios

## 🔧 Extension Points

### Creating Custom Agents

Extend the `BaseAgent` class:

```csharp
public class MyCustomAgent : BaseAgent
{
    public MyCustomAgent() : base("Custom Agent", "Description", AgentType.Strategy)
    {
    }

    protected override void InitializeDefaultParameters()
    {
        // Set default parameters
    }

    protected override async Task OnStartAsync()
    {
        // Startup logic
    }

    protected override async Task MainLoop(CancellationToken token)
    {
        // Main execution loop
    }
}
```

### Adding New Agent Types

1. Update `AgentType` enum in `AgentTypes.cs`
2. Implement agent-specific functionality
3. Register with `AgentManager`

## 🎯 Future Enhancements

- **Intelligence Agents**: Market data analysis and sentiment
- **Execution Agents**: Order routing and execution optimization  
- **Supervisor Agents**: Cross-agent coordination and decision making
- **Integration**: Real broker API connections (Alpaca, Interactive Brokers)
- **Persistence**: Strategy backtesting and historical performance
- **Machine Learning**: Adaptive strategy parameters
- **Portfolio Optimization**: Modern portfolio theory integration

## 📈 Integration with NovaSignal Desktop

This multi-agent system is designed to integrate seamlessly with the NovaSignal Desktop application:

- Real-time chart data integration
- Strategy visualization on charts
- Risk metrics dashboard
- Trade signal alerts
- Performance monitoring panels

## 🔐 Risk Disclaimer

This system is for educational and simulation purposes. Real trading involves significant financial risk. Always test thoroughly before using with real capital and consider consulting with financial professionals.
