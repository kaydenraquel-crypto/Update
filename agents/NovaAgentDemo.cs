using System;
using System.Threading.Tasks;
using System.Collections.Generic;
using NovaSignal.Agents.Core;
using NovaSignal.Agents.Strategies;
using NovaSignal.Agents.Risk;

namespace NovaSignal.Agents
{
    /// <summary>
    /// Demo application for the NovaAgent multi-agent trading system
    /// </summary>
    public class NovaAgentDemo
    {
        private AgentManager _agentManager;
        private MovingAverageAgent _maAgent;
        private RiskManagerAgent _riskAgent;

        public NovaAgentDemo()
        {
            _agentManager = new AgentManager();
            
            // Subscribe to system events
            _agentManager.AgentStatusChanged += OnAgentStatusChanged;
            _agentManager.AgentLogMessage += OnAgentLogMessage;
            _agentManager.TradeSignalReceived += OnTradeSignalReceived;
            _agentManager.AgentPerformanceUpdate += OnAgentPerformanceUpdate;
            _agentManager.SystemEvent += OnSystemEvent;
        }

        public async Task RunDemoAsync()
        {
            Console.WriteLine("=== NovaAgent Multi-Agent Trading System Demo ===\n");
            
            try
            {
                // Initialize agents
                await InitializeAgents();
                
                // Start the system
                await StartSystem();
                
                // Run demonstration
                await RunDemonstration();
                
                // Stop the system
                await StopSystem();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Demo error: {ex.Message}");
            }
            
            Console.WriteLine("\n=== Demo completed ===");
        }

        private async Task InitializeAgents()
        {
            Console.WriteLine("Initializing agents...");
            
            // Create Moving Average Strategy Agent
            _maAgent = new MovingAverageAgent();
            
            // Customize parameters
            var maParams = new Dictionary<string, object>
            {
                ["FastPeriod"] = 5,
                ["SlowPeriod"] = 15,
                ["PositionSize"] = 200.0,
                ["UpdateIntervalMs"] = 3000,
                ["Symbol"] = "AAPL"
            };
            _maAgent.UpdateParameters(maParams);
            
            // Create Risk Manager Agent
            _riskAgent = new RiskManagerAgent();
            
            var riskParams = new Dictionary<string, object>
            {
                ["MaxPortfolioRisk"] = 0.03, // 3%
                ["MaxPositionSize"] = 0.15,  // 15%
                ["StopLossPercent"] = 0.025, // 2.5%
                ["MaxDailyLoss"] = 0.08,     // 8%
                ["MonitoringIntervalMs"] = 2000
            };
            _riskAgent.UpdateParameters(riskParams);
            
            // Register agents with manager
            _agentManager.RegisterAgent(_maAgent);
            _agentManager.RegisterAgent(_riskAgent);
            
            Console.WriteLine($"✓ Registered {_agentManager.TotalAgentCount} agents\n");
        }

        private async Task StartSystem()
        {
            Console.WriteLine("Starting NovaAgent system...");
            
            await _agentManager.StartAllAgentsAsync();
            
            Console.WriteLine($"✓ System started with {_agentManager.ActiveAgentCount} active agents\n");
            
            // Display initial status
            DisplaySystemStatus();
        }

        private async Task RunDemonstration()
        {
            Console.WriteLine("Running live demonstration for 30 seconds...\n");
            
            var startTime = DateTime.UtcNow;
            var demoLength = TimeSpan.FromSeconds(30);
            
            while (DateTime.UtcNow - startTime < demoLength)
            {
                await Task.Delay(5000); // Update every 5 seconds
                
                // Display system status
                DisplaySystemStatus();
                
                // Process any trade signals
                ProcessTradeSignals();
            }
            
            Console.WriteLine("\nDemonstration period completed.");
        }

        private async Task StopSystem()
        {
            Console.WriteLine("\nStopping NovaAgent system...");
            
            await _agentManager.StopAllAgentsAsync();
            
            Console.WriteLine("✓ System stopped gracefully\n");
            
            // Display final report
            DisplayFinalReport();
        }

        private void DisplaySystemStatus()
        {
            var status = _agentManager.GetSystemStatus();
            var riskMetrics = _riskAgent.GetRiskMetrics();
            var maStatus = _maAgent.GetStrategyStatus();
            
            Console.WriteLine($"[{DateTime.Now:HH:mm:ss}] === System Status ===");
            Console.WriteLine($"Active Agents: {status.ActiveAgents}/{status.TotalAgents}");
            Console.WriteLine($"Total P&L: {status.TotalPnL:C}");
            Console.WriteLine($"Daily P&L: {status.DailyPnL:C}");
            Console.WriteLine($"Total Trades: {status.TotalTrades}");
            Console.WriteLine($"Portfolio Value: {riskMetrics.PortfolioValue:C}");
            Console.WriteLine($"Risk Ratio: {riskMetrics.RiskRatio:P2}");
            Console.WriteLine($"MA Strategy - Price: {maStatus.CurrentPrice:C}, Fast MA: {maStatus.FastMA:C}, Slow MA: {maStatus.SlowMA:C}");
            Console.WriteLine($"Position: {(maStatus.IsLong ? "LONG" : maStatus.IsShort ? "SHORT" : "NONE")}");
            Console.WriteLine();
        }

        private void ProcessTradeSignals()
        {
            var signals = _agentManager.GetPendingTradeSignals();
            
            foreach (var signal in signals)
            {
                Console.WriteLine($"📈 TRADE SIGNAL: {signal.Action} {signal.Quantity} {signal.Symbol} @ {signal.Price:C}");
                Console.WriteLine($"   Reason: {signal.Reason}");
                Console.WriteLine($"   Agent: {signal.AgentName}");
                
                // Simulate position update for risk management
                if (signal.Action == TradeAction.Buy)
                {
                    _riskAgent.UpdatePosition(signal.Symbol, signal.Quantity, signal.Price, true);
                }
                else if (signal.Action == TradeAction.Sell)
                {
                    _riskAgent.UpdatePosition(signal.Symbol, signal.Quantity, signal.Price, false);
                }
                else if (signal.Action == TradeAction.Close)
                {
                    _riskAgent.RemovePosition(signal.Symbol);
                }
                
                Console.WriteLine();
            }
        }

        private void DisplayFinalReport()
        {
            var status = _agentManager.GetSystemStatus();
            var riskMetrics = _riskAgent.GetRiskMetrics();
            
            Console.WriteLine("=== Final System Report ===");
            Console.WriteLine($"Total Runtime: {DateTime.UtcNow.Subtract(DateTime.UtcNow.AddSeconds(-30)):mm\\:ss}");
            Console.WriteLine($"Final Portfolio Value: {riskMetrics.PortfolioValue:C}");
            Console.WriteLine($"Total P&L: {status.TotalPnL:C}");
            Console.WriteLine($"Total Trades Executed: {status.TotalTrades}");
            Console.WriteLine($"Risk Events: {riskMetrics.RecentRiskEvents.Count}");
            Console.WriteLine();
            
            // Display agent summaries
            foreach (var agentSummary in status.AgentsSummary)
            {
                Console.WriteLine($"Agent: {agentSummary.Name}");
                Console.WriteLine($"  Status: {agentSummary.Status}");
                Console.WriteLine($"  Type: {agentSummary.Type}");
                Console.WriteLine($"  P&L: {agentSummary.TotalPnL:C}");
                Console.WriteLine($"  Trades: {agentSummary.TotalTrades}");
                Console.WriteLine($"  Win Rate: {agentSummary.WinRate:P1}");
                Console.WriteLine();
            }
        }

        #region Event Handlers

        private void OnAgentStatusChanged(object sender, AgentStatusChangedEventArgs e)
        {
            var agent = _agentManager.GetAgent(e.AgentId);
            if (agent != null)
            {
                Console.WriteLine($"🔄 Agent {agent.Name} status changed to: {e.NewStatus}");
            }
        }

        private void OnAgentLogMessage(object sender, AgentLogEventArgs e)
        {
            var levelIcon = e.Level switch
            {
                LogLevel.Debug => "🔍",
                LogLevel.Info => "ℹ️",
                LogLevel.Warning => "⚠️",
                LogLevel.Error => "❌",
                LogLevel.Critical => "🚨",
                _ => "📝"
            };
            
            // Only show important messages to avoid spam
            if (e.Level >= LogLevel.Info)
            {
                Console.WriteLine($"{levelIcon} [{e.AgentName}] {e.Message}");
            }
        }

        private void OnTradeSignalReceived(object sender, TradeSignalEventArgs e)
        {
            // Signals are processed in ProcessTradeSignals method
        }

        private void OnAgentPerformanceUpdate(object sender, AgentPerformanceEventArgs e)
        {
            var agent = _agentManager.GetAgent(e.AgentId);
            if (agent != null && e.TotalTrades % 5 == 0) // Show every 5th trade update
            {
                Console.WriteLine($"📊 {agent.Name} Performance: P&L={e.TotalPnL:C}, Trades={e.TotalTrades}, Win Rate={e.WinRate:P1}");
            }
        }

        private void OnSystemEvent(object sender, SystemEventArgs e)
        {
            var eventIcon = e.EventType switch
            {
                SystemEventType.SystemStarting => "🚀",
                SystemEventType.SystemStarted => "✅",
                SystemEventType.SystemStopping => "⏹️",
                SystemEventType.SystemStopped => "🛑",
                SystemEventType.AgentRegistered => "📝",
                SystemEventType.AgentUnregistered => "🗑️",
                SystemEventType.EmergencyStop => "🚨",
                _ => "🔔"
            };
            
            Console.WriteLine($"{eventIcon} SYSTEM: {e.Message}");
        }

        #endregion

        #region Static Entry Point

        public static async Task Main(string[] args)
        {
            var demo = new NovaAgentDemo();
            await demo.RunDemoAsync();
            
            Console.WriteLine("Press any key to exit...");
            Console.ReadKey();
        }

        #endregion
    }
}
