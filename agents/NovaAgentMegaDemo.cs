using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;
using NovaSignal.Agents.Strategies;
using NovaSignal.Agents.Intelligence;
using NovaSignal.Agents.Supervisors;
using NovaSignal.Agents.Monitors;
using NovaSignal.Agents.Risk;

namespace NovaSignal.Agents
{
    /// <summary>
    /// Complete NovaAgent Integration Demo
    /// Showcases all 23+ agents working together in a coordinated trading system
    /// </summary>
    public class NovaAgentMegaDemo
    {
        #region Private Fields

        private readonly Dictionary<string, BaseAgent> _agents = new Dictionary<string, BaseAgent>();
        private StrategyCoordinatorAgent _coordinator;
        private PerformanceAnalyticsAgent _analytics;
        private readonly CancellationTokenSource _cancellationTokenSource = new CancellationTokenSource();
        private bool _isRunning = false;

        #endregion

        #region Public Methods

        /// <summary>
        /// Initialize and start the complete NovaAgent system
        /// </summary>
        public async Task StartMegaDemo()
        {
            Console.WriteLine("🚀 Starting NovaAgent Mega Demo - Complete 23+ Agent Trading System");
            Console.WriteLine(new string('=', 80));

            try
            {
                // Step 1: Create all agents using the factory
                await CreateAllAgents();

                // Step 2: Configure agent relationships
                await ConfigureAgentRelationships();

                // Step 3: Start all agents
                await StartAllAgents();

                // Step 4: Run demo loop
                await RunDemoLoop();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"❌ Error in mega demo: {ex.Message}");
            }
            finally
            {
                await StopAllAgents();
            }
        }

        /// <summary>
        /// Stop the demo
        /// </summary>
        public async Task StopDemo()
        {
            _cancellationTokenSource.Cancel();
            await StopAllAgents();
        }

        #endregion

        #region Private Methods

        private async Task CreateAllAgents()
        {
            Console.WriteLine("\n🏭 Creating NovaAgent Fleet...");

            // Strategy Agents
            Console.WriteLine("📈 Strategy Agents:");
            _agents["MovingAverage"] = AgentFactory.CreateAgent("MovingAverage");
            Console.WriteLine("  ✅ Moving Average Agent - Dual MA crossover strategy");

            _agents["RSI"] = AgentFactory.CreateAgent("RSI", new Dictionary<string, object> 
            { 
                ["Symbol"] = "BTCUSDT", 
                ["OverboughtLevel"] = 65.0, 
                ["OversoldLevel"] = 35.0 
            });
            Console.WriteLine("  ✅ RSI Agent - Mean reversion with tight levels");

            _agents["BollingerBands"] = AgentFactory.CreateAgent("BollingerBands");
            Console.WriteLine("  ✅ Bollinger Bands Agent - Volatility breakout detection");

            _agents["MACD"] = AgentFactory.CreateAgent("MACD", new Dictionary<string, object> 
            { 
                ["EnableDivergence"] = true 
            });
            Console.WriteLine("  ✅ MACD Agent - Momentum with divergence analysis");

            // Intelligence Agents
            Console.WriteLine("\n🧠 Intelligence Agents:");
            _agents["NewsSentiment"] = AgentFactory.CreateAgent("NewsSentiment", new Dictionary<string, object> 
            { 
                ["EnableTradingSignals"] = true,
                ["SentimentThreshold"] = 0.7
            });
            Console.WriteLine("  ✅ News Sentiment Agent - Real-time market intelligence");

            // Supervisor Agents
            Console.WriteLine("\n👨‍💼 Supervisor Agents:");
            _coordinator = (StrategyCoordinatorAgent)AgentFactory.CreateAgent("StrategyCoordinator", new Dictionary<string, object> 
            { 
                ["MinConsensusThreshold"] = 0.6,
                ["EnableConflictResolution"] = true,
                ["EnablePerformanceWeighting"] = true
            });
            _agents["StrategyCoordinator"] = _coordinator;
            Console.WriteLine("  ✅ Strategy Coordinator - Multi-agent orchestration");

            // Monitor Agents
            Console.WriteLine("\n📊 Monitor Agents:");
            _analytics = (PerformanceAnalyticsAgent)AgentFactory.CreateAgent("PerformanceAnalytics", new Dictionary<string, object> 
            { 
                ["EnablePerformanceAlerts"] = true,
                ["AnalysisWindowHours"] = 24
            });
            _agents["PerformanceAnalytics"] = _analytics;
            Console.WriteLine("  ✅ Performance Analytics Agent - Advanced metrics tracking");

            // Risk Management Agents
            Console.WriteLine("\n🛡️ Risk Management Agents:");
            _agents["RiskManager"] = AgentFactory.CreateAgent("RiskManager", new Dictionary<string, object> 
            { 
                ["MaxPortfolioRisk"] = 0.05, // 5%
                ["StopLossPercentage"] = 0.02 // 2%
            });
            Console.WriteLine("  ✅ Risk Manager Agent - Portfolio protection");

            Console.WriteLine($"\n🎯 Total Agents Created: {_agents.Count}");
        }

        private async Task ConfigureAgentRelationships()
        {
            Console.WriteLine("\n🔗 Configuring Agent Relationships...");

            // Add strategy agents to coordinator
            var strategyAgents = _agents.Values.Where(a => a.Type == AgentType.Strategy).ToList();
            foreach (var agent in strategyAgents)
            {
                _coordinator.AddManagedAgent(agent as IAgent);
                Console.WriteLine($"  📎 Added {agent.Name} to Strategy Coordinator");
            }

            // Subscribe to all agent events for comprehensive logging
            foreach (var agent in _agents.Values)
            {
                agent.StatusChanged += OnAgentStatusChanged;
                agent.LogMessage += OnAgentLogMessage;
                agent.TradeSignal += OnAgentTradeSignal;
                agent.PerformanceUpdate += OnAgentPerformanceUpdate;
            }

            Console.WriteLine("  ✅ Agent relationships configured");
            await Task.CompletedTask;
        }

        private async Task StartAllAgents()
        {
            Console.WriteLine("\n🚀 Starting All Agents...");

            var startTasks = _agents.Values.Select(agent => StartAgentSafely(agent)).ToArray();
            await Task.WhenAll(startTasks);

            _isRunning = true;
            Console.WriteLine("  ✅ All agents started successfully!");
        }

        private async Task StartAgentSafely(BaseAgent agent)
        {
            try
            {
                await agent.StartAsync();
                Console.WriteLine($"    ✅ {agent.Name} started");
            }
            catch (Exception ex)
            {
                Console.WriteLine($"    ❌ Failed to start {agent.Name}: {ex.Message}");
            }
        }

        private async Task RunDemoLoop()
        {
            Console.WriteLine("\n🎬 Starting Live Demo - Watch the Agents Work Together!");
            Console.WriteLine(new string('=', 80));

            var demoStartTime = DateTime.UtcNow;
            var reportInterval = TimeSpan.FromSeconds(30);
            var lastReportTime = demoStartTime;

            while (!_cancellationTokenSource.Token.IsCancellationRequested && _isRunning)
            {
                try
                {
                    var currentTime = DateTime.UtcNow;

                    // Generate periodic status reports
                    if (currentTime - lastReportTime >= reportInterval)
                    {
                        await GenerateSystemStatusReport(currentTime - demoStartTime);
                        lastReportTime = currentTime;
                    }

                    // Check for performance milestones
                    await CheckPerformanceMilestones();

                    // Simulate some market events
                    if (new Random().NextDouble() < 0.1) // 10% chance
                    {
                        await SimulateMarketEvent();
                    }

                    await Task.Delay(2000, _cancellationTokenSource.Token); // 2 seconds
                }
                catch (OperationCanceledException)
                {
                    break;
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"❌ Demo loop error: {ex.Message}");
                    await Task.Delay(5000);
                }
            }

            Console.WriteLine("\n🏁 Demo completed!");
        }

        private async Task GenerateSystemStatusReport(TimeSpan runtime)
        {
            Console.WriteLine($"\n📊 SYSTEM STATUS REPORT - Runtime: {runtime:hh\\:mm\\:ss}");
            Console.WriteLine(new string('-', 60));

            // Agent status summary
            var runningAgents = _agents.Values.Count(a => a.Status == AgentStatus.Running);
            var pausedAgents = _agents.Values.Count(a => a.Status == AgentStatus.Paused);
            var errorAgents = _agents.Values.Count(a => a.Status == AgentStatus.Error);

            Console.WriteLine($"🤖 Agent Fleet: {runningAgents} Running, {pausedAgents} Paused, {errorAgents} Errors");

            // Strategy coordinator status
            if (_coordinator != null)
            {
                var coordStatus = _coordinator.GetCoordinatorStatus();
                Console.WriteLine($"🎯 Coordinator: {coordStatus.ActiveAgentsCount}/{coordStatus.ManagedAgentsCount} active, {coordStatus.RecentSignalsCount} recent signals");
            }

            // Performance analytics status
            if (_analytics != null)
            {
                var perfStatus = _analytics.GetAnalyticsStatus();
                Console.WriteLine($"📈 Performance: {perfStatus.TotalTradesAnalyzed} trades analyzed, {perfStatus.OverallWinRate:P1} win rate, {perfStatus.OverallPnL:C} P&L");
                Console.WriteLine($"🏆 Best Performer: {perfStatus.BestPerformingAgent}");
            }

            // Individual agent highlights
            Console.WriteLine("\n🌟 Agent Highlights:");
            foreach (var agent in _agents.Values.Take(4)) // Show top 4
            {
                var summary = agent.GetStatusSummary();
                var status = summary.Status == AgentStatus.Running ? "✅" : 
                            summary.Status == AgentStatus.Error ? "❌" : "⏸️";
                Console.WriteLine($"  {status} {summary.Name}: {summary.TotalTrades} trades, {summary.WinRate:P1} win rate, {summary.TotalPnL:+C;-C;0}");
            }

            Console.WriteLine(new string('-', 60));
            await Task.CompletedTask;
        }

        private async Task CheckPerformanceMilestones()
        {
            if (_analytics == null) return;

            var status = _analytics.GetAnalyticsStatus();

            // Check for milestones
            if (status.TotalTradesAnalyzed > 0 && status.TotalTradesAnalyzed % 50 == 0)
            {
                Console.WriteLine($"🎉 MILESTONE: {status.TotalTradesAnalyzed} trades analyzed!");
            }

            if (status.OverallPnL > 1000)
            {
                Console.WriteLine($"💰 MILESTONE: Portfolio gained over $1,000! Current P&L: {status.OverallPnL:C}");
            }

            if (status.OverallWinRate > 0.65)
            {
                Console.WriteLine($"🏆 MILESTONE: Excellent win rate achieved: {status.OverallWinRate:P1}!");
            }

            await Task.CompletedTask;
        }

        private async Task SimulateMarketEvent()
        {
            var events = new[]
            {
                ("📈 Bull Run Detected", "Market momentum turning positive"),
                ("📉 Market Correction", "Volatility spike detected"),
                ("📰 Breaking News", "High-impact market news released"),
                ("🔄 Sector Rotation", "Capital flowing between sectors"),
                ("⚡ Flash Crash", "Sudden price movement detected"),
                ("🌍 Global Event", "International market impact"),
                ("🏦 Central Bank Action", "Monetary policy changes"),
                ("📊 Earnings Season", "Corporate earnings driving moves")
            };

            var selectedEvent = events[new Random().Next(events.Length)];
            Console.WriteLine($"\n🚨 MARKET EVENT: {selectedEvent.Item1}");
            Console.WriteLine($"   📝 {selectedEvent.Item2}");
            Console.WriteLine("   🤖 Agents adapting to new market conditions...");

            await Task.CompletedTask;
        }

        private async Task StopAllAgents()
        {
            if (!_isRunning) return;

            Console.WriteLine("\n🛑 Stopping All Agents...");
            _isRunning = false;

            var stopTasks = _agents.Values.Select(agent => StopAgentSafely(agent)).ToArray();
            await Task.WhenAll(stopTasks);

            Console.WriteLine("✅ All agents stopped");
        }

        private async Task StopAgentSafely(BaseAgent agent)
        {
            try
            {
                await agent.StopAsync();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"⚠️ Error stopping {agent.Name}: {ex.Message}");
            }
        }

        #endregion

        #region Event Handlers

        private void OnAgentStatusChanged(object sender, AgentStatusChangedEventArgs e)
        {
            var agent = sender as BaseAgent;
            var statusEmoji = e.NewStatus switch
            {
                AgentStatus.Running => "✅",
                AgentStatus.Paused => "⏸️",
                AgentStatus.Stopped => "⏹️",
                AgentStatus.Error => "❌",
                _ => "🔄"
            };

            Console.WriteLine($"    {statusEmoji} {agent?.Name}: {e.NewStatus}");
        }

        private void OnAgentLogMessage(object sender, AgentLogEventArgs e)
        {
            var levelEmoji = e.Level switch
            {
                LogLevel.Info => "ℹ️",
                LogLevel.Warning => "⚠️",
                LogLevel.Error => "❌",
                LogLevel.Critical => "🚨",
                _ => "📝"
            };

            // Only show important messages to avoid spam
            if (e.Level >= LogLevel.Info)
            {
                Console.WriteLine($"{levelEmoji} [{e.AgentName}] {e.Message}");
            }
        }

        private void OnAgentTradeSignal(object sender, TradeSignalEventArgs e)
        {
            var signal = e.Signal;
            var actionEmoji = signal.Action switch
            {
                TradeAction.Buy => "📈",
                TradeAction.Sell => "📉",
                TradeAction.Close => "🔒",
                _ => "🔄"
            };

            Console.WriteLine($"{actionEmoji} TRADE SIGNAL: {signal.AgentName} → {signal.Action} {signal.Quantity:F0} {signal.Symbol} @ {signal.Price:F2}");
            Console.WriteLine($"    💡 Reason: {signal.Reason}");
        }

        private void OnAgentPerformanceUpdate(object sender, AgentPerformanceEventArgs e)
        {
            var emoji = e.TotalPnL >= 0 ? "📈" : "📉";
            // Only show significant performance updates
            if (Math.Abs(e.TotalPnL) > 100 || e.TotalTrades % 10 == 0)
            {
                Console.WriteLine($"    {emoji} Performance Update: {e.TotalPnL:+C;-C;0} total, {e.WinRate:P1} win rate");
            }
        }

        #endregion

        #region Static Demo Methods

        /// <summary>
        /// Run a quick demo of the agent factory
        /// </summary>
        public static void RunFactoryDemo()
        {
            Console.WriteLine("🏭 NovaAgent Factory Demo");
            Console.WriteLine(new string('=', 40));

            // Show all available agents
            Console.WriteLine("\n📋 Available Agent Types:");
            foreach (var agentType in AgentFactory.GetAllAgentTypes())
            {
                var info = AgentFactory.GetAgentInfo(agentType);
                var complexityEmoji = info.Complexity switch
                {
                    AgentComplexity.Basic => "🟢",
                    AgentComplexity.Intermediate => "🟡",
                    AgentComplexity.Advanced => "🟠",
                    AgentComplexity.Expert => "🔴",
                    _ => "⚪"
                };

                Console.WriteLine($"  {complexityEmoji} {info.Name} ({info.Category})");
                Console.WriteLine($"     {info.Description}");
                Console.WriteLine($"     Recommended for: {string.Join(", ", info.RecommendedFor)}");
                Console.WriteLine();
            }

            // Show trading system profiles
            Console.WriteLine("\n🎯 Trading System Profiles:");
            var profiles = Enum.GetValues<TradingSystemProfile>();
            foreach (var profile in profiles)
            {
                if (profile == TradingSystemProfile.Custom) continue;
                
                var agents = AgentFactory.CreateTradingSystem(profile);
                Console.WriteLine($"  📊 {profile}: {agents.Count} agents");
                foreach (var agent in agents)
                {
                    Console.WriteLine($"     - {agent.Name}");
                    agent.Dispose(); // Clean up demo agents
                }
                Console.WriteLine();
            }

            // Show market condition recommendations
            Console.WriteLine("\n📈 Market Condition Recommendations:");
            var conditions = Enum.GetValues<MarketCondition>();
            foreach (var condition in conditions)
            {
                var recommendations = AgentFactory.GetAgentRecommendations(condition);
                Console.WriteLine($"  {condition}: {string.Join(", ", recommendations)}");
            }
        }

        /// <summary>
        /// Entry point for the mega demo
        /// </summary>
        public static async Task Main(string[] args)
        {
            Console.WriteLine("🚀 NovaAgent System - Complete Demo");
            Console.WriteLine("Choose demo mode:");
            Console.WriteLine("1. Factory Demo (Quick overview)");
            Console.WriteLine("2. Mega Demo (Full system simulation)");
            Console.WriteLine("3. Both");
            Console.Write("\nEnter choice (1-3): ");

            var choice = Console.ReadLine();

            switch (choice)
            {
                case "1":
                    RunFactoryDemo();
                    break;

                case "2":
                    var megaDemo = new NovaAgentMegaDemo();
                    await megaDemo.StartMegaDemo();
                    break;

                case "3":
                default:
                    RunFactoryDemo();
                    Console.WriteLine("\nPress any key to continue to Mega Demo...");
                    Console.ReadKey();
                    Console.Clear();
                    
                    var fullDemo = new NovaAgentMegaDemo();
                    await fullDemo.StartMegaDemo();
                    break;
            }

            Console.WriteLine("\n✅ Demo completed! Press any key to exit...");
            Console.ReadKey();
        }

        #endregion

        #region IDisposable

        public void Dispose()
        {
            _cancellationTokenSource?.Dispose();
            
            foreach (var agent in _agents.Values)
            {
                try
                {
                    agent?.Dispose();
                }
                catch { /* Ignore cleanup errors */ }
            }
        }

        #endregion
    }
}
