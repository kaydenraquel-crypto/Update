using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Monitors
{
    /// <summary>
    /// Performance Analytics Monitor Agent
    /// Tracks and analyzes strategy performance with advanced metrics
    /// </summary>
    public class PerformanceAnalyticsAgent : BaseAgent
    {
        #region Private Fields

        private List<TradeRecord> _tradeHistory = new List<TradeRecord>();
        private List<PerformanceSnapshot> _performanceSnapshots = new List<PerformanceSnapshot>();
        private Dictionary<string, AgentPerformanceTracker> _agentTrackers = new Dictionary<string, AgentPerformanceTracker>();
        private DateTime _lastAnalysisTime = DateTime.MinValue;
        private readonly Random _random = new Random();

        #endregion

        #region Parameters

        private int UpdateInterval => (int)(Parameters.GetValueOrDefault("UpdateIntervalMs", 15000)); // 15 seconds
        private int AnalysisWindow => (int)(Parameters.GetValueOrDefault("AnalysisWindowHours", 24)); // 24 hours
        private double DrawdownAlert => (double)(Parameters.GetValueOrDefault("DrawdownAlertThreshold", 0.15)); // 15%
        private double LowWinRateAlert => (double)(Parameters.GetValueOrDefault("LowWinRateAlert", 0.35)); // 35%
        private bool EnablePerformanceAlerts => (bool)(Parameters.GetValueOrDefault("EnablePerformanceAlerts", true));
        private int MinTradesForAnalysis => (int)(Parameters.GetValueOrDefault("MinTradesForAnalysis", 5));

        #endregion

        #region Constructor

        public PerformanceAnalyticsAgent() : base(
            "Performance Analytics Agent",
            "Advanced performance tracking and strategy analysis",
            AgentType.Monitor)
        {
        }

        #endregion

        #region BaseAgent Implementation

        protected override void InitializeDefaultParameters()
        {
            Parameters["UpdateIntervalMs"] = 15000;
            Parameters["AnalysisWindowHours"] = 24;
            Parameters["DrawdownAlertThreshold"] = 0.15;
            Parameters["LowWinRateAlert"] = 0.35;
            Parameters["EnablePerformanceAlerts"] = true;
            Parameters["MinTradesForAnalysis"] = 5;

            // This is a monitoring agent, no trading
            MaxPositionSize = 0;
            MaxDailyLoss = 0;
            RiskPerTrade = 0;
        }

        protected override async Task OnStartAsync()
        {
            Log("Starting Performance Analytics Agent", LogLevel.Info);
            Log($"Analysis Window: {AnalysisWindow}h, Drawdown Alert: {DrawdownAlert:P1}, Win Rate Alert: {LowWinRateAlert:P1}", LogLevel.Info);

            await InitializePerformanceTracking();
            await Task.CompletedTask;
        }

        protected override async Task OnStopAsync()
        {
            Log("Performance Analytics Agent stopped", LogLevel.Info);
            await GenerateFinalPerformanceReport();
            await Task.CompletedTask;
        }

        protected override async Task MainLoop(CancellationToken cancellationToken)
        {
            Log("Starting performance analytics loop", LogLevel.Info);

            while (!cancellationToken.IsCancellationRequested)
            {
                try
                {
                    if (Status == AgentStatus.Paused)
                    {
                        await Task.Delay(1000, cancellationToken);
                        continue;
                    }

                    // Simulate receiving trade data
                    await SimulateTradeData();

                    // Analyze performance metrics
                    await AnalyzePerformance();

                    // Check for performance alerts
                    if (EnablePerformanceAlerts)
                    {
                        await CheckPerformanceAlerts();
                    }

                    // Take performance snapshot
                    await TakePerformanceSnapshot();

                    // Generate periodic reports
                    await GeneratePerformanceReports();

                    await Task.Delay(UpdateInterval, cancellationToken);
                }
                catch (OperationCanceledException)
                {
                    Log("Performance analytics loop cancelled", LogLevel.Info);
                    break;
                }
                catch (Exception ex)
                {
                    Log($"Error in performance analytics loop: {ex.Message}", LogLevel.Error);
                    await Task.Delay(5000, cancellationToken);
                }
            }

            Log("Performance analytics loop ended", LogLevel.Info);
        }

        #endregion

        #region Private Methods

        private async Task InitializePerformanceTracking()
        {
            // Initialize with some historical data
            var agents = new[] { "MovingAverageAgent", "RSIAgent", "BollingerBandsAgent", "MACDAgent" };
            
            foreach (var agentName in agents)
            {
                var agentId = Guid.NewGuid().ToString();
                _agentTrackers[agentId] = new AgentPerformanceTracker
                {
                    AgentId = agentId,
                    AgentName = agentName,
                    StartTime = DateTime.UtcNow.AddHours(-AnalysisWindow)
                };

                // Generate some historical trades
                await GenerateHistoricalTrades(agentId, agentName);
            }

            Log($"Initialized performance tracking for {agents.Length} agents", LogLevel.Info);
            await Task.CompletedTask;
        }

        private async Task GenerateHistoricalTrades(string agentId, string agentName)
        {
            var tradeCount = _random.Next(10, 25);
            var basePrice = 150.0;

            for (int i = 0; i < tradeCount; i++)
            {
                var trade = new TradeRecord
                {
                    TradeId = Guid.NewGuid().ToString(),
                    AgentId = agentId,
                    AgentName = agentName,
                    Symbol = "BTCUSDT",
                    Action = _random.NextDouble() > 0.5 ? "BUY" : "SELL",
                    Price = basePrice + (_random.NextDouble() - 0.5) * 20,
                    Quantity = 100 + _random.Next(-20, 21),
                    Timestamp = DateTime.UtcNow.AddMinutes(-_random.Next(1, AnalysisWindow * 60)),
                    PnL = (_random.NextDouble() - 0.4) * 100, // Slightly positive bias
                    IsWinning = false // Will be set based on PnL
                };

                trade.IsWinning = trade.PnL > 0;
                _tradeHistory.Add(trade);
            }

            await Task.CompletedTask;
        }

        private async Task SimulateTradeData()
        {
            // Simulate receiving new trade data occasionally
            if (_random.NextDouble() < 0.3) // 30% chance of new trade
            {
                var agentIds = _agentTrackers.Keys.ToArray();
                if (agentIds.Any())
                {
                    var selectedAgentId = agentIds[_random.Next(agentIds.Length)];
                    var tracker = _agentTrackers[selectedAgentId];

                    var trade = new TradeRecord
                    {
                        TradeId = Guid.NewGuid().ToString(),
                        AgentId = selectedAgentId,
                        AgentName = tracker.AgentName,
                        Symbol = "BTCUSDT",
                        Action = _random.NextDouble() > 0.5 ? "BUY" : "SELL",
                        Price = 150 + (_random.NextDouble() - 0.5) * 30,
                        Quantity = 100 + _random.Next(-30, 31),
                        Timestamp = DateTime.UtcNow,
                        PnL = (_random.NextDouble() - 0.35) * 80, // Market tendency bias
                        IsWinning = false
                    };

                    trade.IsWinning = trade.PnL > 0;
                    _tradeHistory.Add(trade);

                    Log($"📊 New Trade: {tracker.AgentName} {trade.Action} {trade.Symbol} | PnL: {trade.PnL:+F2;-F2;0}", LogLevel.Debug);
                }
            }

            // Keep trade history manageable
            if (_tradeHistory.Count > 1000)
            {
                var cutoffTime = DateTime.UtcNow.AddHours(-AnalysisWindow * 2);
                _tradeHistory = _tradeHistory.Where(t => t.Timestamp > cutoffTime).ToList();
            }

            await Task.CompletedTask;
        }

        private async Task AnalyzePerformance()
        {
            var cutoffTime = DateTime.UtcNow.AddHours(-AnalysisWindow);
            var recentTrades = _tradeHistory.Where(t => t.Timestamp > cutoffTime).ToList();

            foreach (var agentId in _agentTrackers.Keys)
            {
                var agentTrades = recentTrades.Where(t => t.AgentId == agentId).ToList();
                if (agentTrades.Count < MinTradesForAnalysis) continue;

                var tracker = _agentTrackers[agentId];
                
                // Calculate basic metrics
                tracker.TotalTrades = agentTrades.Count;
                tracker.WinningTrades = agentTrades.Count(t => t.IsWinning);
                tracker.WinRate = tracker.TotalTrades > 0 ? (double)tracker.WinningTrades / tracker.TotalTrades : 0;
                tracker.TotalPnL = agentTrades.Sum(t => t.PnL);
                tracker.AveragePnL = tracker.TotalTrades > 0 ? tracker.TotalPnL / tracker.TotalTrades : 0;

                // Calculate advanced metrics
                await CalculateAdvancedMetrics(tracker, agentTrades);
            }

            _lastAnalysisTime = DateTime.UtcNow;
            await Task.CompletedTask;
        }

        private async Task CalculateAdvancedMetrics(AgentPerformanceTracker tracker, List<TradeRecord> trades)
        {
            if (!trades.Any()) return;

            // Calculate Sharpe Ratio (simplified)
            var returns = trades.Select(t => t.PnL).ToList();
            var avgReturn = returns.Average();
            var stdDev = Math.Sqrt(returns.Select(r => Math.Pow(r - avgReturn, 2)).Average());
            tracker.SharpeRatio = stdDev > 0 ? avgReturn / stdDev * Math.Sqrt(252) : 0; // Annualized

            // Calculate Maximum Drawdown
            var runningPnL = 0.0;
            var peak = 0.0;
            var maxDrawdown = 0.0;

            foreach (var trade in trades.OrderBy(t => t.Timestamp))
            {
                runningPnL += trade.PnL;
                peak = Math.Max(peak, runningPnL);
                var drawdown = (peak - runningPnL) / Math.Max(1, peak);
                maxDrawdown = Math.Max(maxDrawdown, drawdown);
            }
            tracker.MaxDrawdown = maxDrawdown;

            // Calculate Profit Factor
            var grossProfit = trades.Where(t => t.PnL > 0).Sum(t => t.PnL);
            var grossLoss = Math.Abs(trades.Where(t => t.PnL < 0).Sum(t => t.PnL));
            tracker.ProfitFactor = grossLoss > 0 ? grossProfit / grossLoss : grossProfit > 0 ? 10 : 0;

            // Calculate Average Win/Loss
            var winningTrades = trades.Where(t => t.PnL > 0).ToList();
            var losingTrades = trades.Where(t => t.PnL < 0).ToList();
            tracker.AverageWin = winningTrades.Any() ? winningTrades.Average(t => t.PnL) : 0;
            tracker.AverageLoss = losingTrades.Any() ? Math.Abs(losingTrades.Average(t => t.PnL)) : 0;

            // Calculate Sortino Ratio (downside deviation)
            var negativeReturns = returns.Where(r => r < 0).ToList();
            var downsideDeviation = negativeReturns.Any() ? 
                Math.Sqrt(negativeReturns.Select(r => Math.Pow(r, 2)).Average()) : 1;
            tracker.SortinoRatio = avgReturn / downsideDeviation * Math.Sqrt(252);

            await Task.CompletedTask;
        }

        private async Task CheckPerformanceAlerts()
        {
            foreach (var tracker in _agentTrackers.Values)
            {
                if (tracker.TotalTrades < MinTradesForAnalysis) continue;

                // Drawdown alert
                if (tracker.MaxDrawdown > DrawdownAlert)
                {
                    Log($"🚨 DRAWDOWN ALERT: {tracker.AgentName} - {tracker.MaxDrawdown:P1} drawdown (threshold: {DrawdownAlert:P1})", LogLevel.Warning);
                }

                // Low win rate alert
                if (tracker.WinRate < LowWinRateAlert)
                {
                    Log($"⚠️ LOW WIN RATE: {tracker.AgentName} - {tracker.WinRate:P1} win rate (threshold: {LowWinRateAlert:P1})", LogLevel.Warning);
                }

                // Negative performance alert
                if (tracker.TotalPnL < -500)
                {
                    Log($"📉 NEGATIVE PERFORMANCE: {tracker.AgentName} - Total PnL: {tracker.TotalPnL:C}", LogLevel.Warning);
                }

                // Exceptional performance recognition
                if (tracker.WinRate > 0.7 && tracker.SharpeRatio > 1.5)
                {
                    Log($"⭐ EXCEPTIONAL PERFORMANCE: {tracker.AgentName} - Win Rate: {tracker.WinRate:P1}, Sharpe: {tracker.SharpeRatio:F2}", LogLevel.Info);
                }
            }

            await Task.CompletedTask;
        }

        private async Task TakePerformanceSnapshot()
        {
            var snapshot = new PerformanceSnapshot
            {
                Timestamp = DateTime.UtcNow,
                TotalAgents = _agentTrackers.Count,
                ActiveAgents = _agentTrackers.Count(t => t.Value.TotalTrades > 0),
                TotalTrades = _agentTrackers.Values.Sum(t => t.TotalTrades),
                TotalPnL = _agentTrackers.Values.Sum(t => t.TotalPnL),
                OverallWinRate = _agentTrackers.Values.Where(t => t.TotalTrades > 0).Average(t => t.WinRate),
                BestPerformingAgent = _agentTrackers.Values.OrderByDescending(t => t.SharpeRatio).FirstOrDefault()?.AgentName ?? "None",
                WorstPerformingAgent = _agentTrackers.Values.OrderBy(t => t.TotalPnL).FirstOrDefault()?.AgentName ?? "None"
            };

            _performanceSnapshots.Add(snapshot);

            // Keep last 100 snapshots
            if (_performanceSnapshots.Count > 100)
            {
                _performanceSnapshots.RemoveAt(0);
            }

            await Task.CompletedTask;
        }

        private async Task GeneratePerformanceReports()
        {
            if (_agentTrackers.Values.All(t => t.TotalTrades < MinTradesForAnalysis)) return;

            var totalPnL = _agentTrackers.Values.Sum(t => t.TotalPnL);
            var totalTrades = _agentTrackers.Values.Sum(t => t.TotalTrades);
            var overallWinRate = _agentTrackers.Values.Where(t => t.TotalTrades > 0).Average(t => t.WinRate);

            Log($"📈 Performance Report: Total PnL: {totalPnL:C} | Trades: {totalTrades} | Win Rate: {overallWinRate:P1}", LogLevel.Info);

            // Top performers
            var topPerformers = _agentTrackers.Values
                .Where(t => t.TotalTrades >= MinTradesForAnalysis)
                .OrderByDescending(t => t.SharpeRatio)
                .Take(2)
                .ToList();

            foreach (var performer in topPerformers)
            {
                Log($"🏆 Top Performer: {performer.AgentName} - Sharpe: {performer.SharpeRatio:F2}, Win Rate: {performer.WinRate:P1}, PnL: {performer.TotalPnL:C}", LogLevel.Info);
            }

            await Task.CompletedTask;
        }

        private async Task GenerateFinalPerformanceReport()
        {
            Log("=== FINAL PERFORMANCE REPORT ===", LogLevel.Info);
            
            foreach (var tracker in _agentTrackers.Values.Where(t => t.TotalTrades > 0))
            {
                Log($"Agent: {tracker.AgentName}", LogLevel.Info);
                Log($"  Trades: {tracker.TotalTrades} (Win Rate: {tracker.WinRate:P1})", LogLevel.Info);
                Log($"  Total PnL: {tracker.TotalPnL:C} (Avg: {tracker.AveragePnL:C})", LogLevel.Info);
                Log($"  Sharpe Ratio: {tracker.SharpeRatio:F2}", LogLevel.Info);
                Log($"  Max Drawdown: {tracker.MaxDrawdown:P1}", LogLevel.Info);
                Log($"  Profit Factor: {tracker.ProfitFactor:F2}", LogLevel.Info);
                Log("", LogLevel.Info);
            }

            await Task.CompletedTask;
        }

        protected override void OnParametersUpdated()
        {
            Log($"Performance Analytics parameters updated - Window: {AnalysisWindow}h, Alerts: {EnablePerformanceAlerts}", LogLevel.Info);
        }

        #endregion

        #region Public Methods

        public PerformanceAnalyticsStatus GetAnalyticsStatus()
        {
            var recentTrades = _tradeHistory.Where(t => t.Timestamp > DateTime.UtcNow.AddHours(-AnalysisWindow)).ToList();
            var latestSnapshot = _performanceSnapshots.LastOrDefault();

            return new PerformanceAnalyticsStatus
            {
                TrackedAgentsCount = _agentTrackers.Count,
                TotalTradesAnalyzed = recentTrades.Count,
                AnalysisWindowHours = AnalysisWindow,
                OverallPnL = _agentTrackers.Values.Sum(t => t.TotalPnL),
                OverallWinRate = _agentTrackers.Values.Where(t => t.TotalTrades > 0).Any() ? 
                    _agentTrackers.Values.Where(t => t.TotalTrades > 0).Average(t => t.WinRate) : 0,
                BestPerformingAgent = _agentTrackers.Values.OrderByDescending(t => t.SharpeRatio).FirstOrDefault()?.AgentName ?? "None",
                LastAnalysisTime = _lastAnalysisTime,
                PerformanceAlertsEnabled = EnablePerformanceAlerts
            };
        }

        public List<AgentPerformanceTracker> GetAgentPerformanceMetrics()
        {
            return _agentTrackers.Values.ToList();
        }

        public List<TradeRecord> GetRecentTrades(int count = 50)
        {
            return _tradeHistory
                .OrderByDescending(t => t.Timestamp)
                .Take(count)
                .ToList();
        }

        #endregion
    }

    #region Supporting Classes

    /// <summary>
    /// Individual trade record
    /// </summary>
    public class TradeRecord
    {
        public string TradeId { get; set; } = string.Empty;
        public string AgentId { get; set; } = string.Empty;
        public string AgentName { get; set; } = string.Empty;
        public string Symbol { get; set; } = string.Empty;
        public string Action { get; set; } = string.Empty;
        public double Price { get; set; }
        public double Quantity { get; set; }
        public DateTime Timestamp { get; set; }
        public double PnL { get; set; }
        public bool IsWinning { get; set; }
    }

    /// <summary>
    /// Agent performance tracking data
    /// </summary>
    public class AgentPerformanceTracker
    {
        public string AgentId { get; set; } = string.Empty;
        public string AgentName { get; set; } = string.Empty;
        public DateTime StartTime { get; set; }
        public int TotalTrades { get; set; }
        public int WinningTrades { get; set; }
        public double WinRate { get; set; }
        public double TotalPnL { get; set; }
        public double AveragePnL { get; set; }
        public double SharpeRatio { get; set; }
        public double SortinoRatio { get; set; }
        public double MaxDrawdown { get; set; }
        public double ProfitFactor { get; set; }
        public double AverageWin { get; set; }
        public double AverageLoss { get; set; }
    }

    /// <summary>
    /// Performance snapshot for historical tracking
    /// </summary>
    public class PerformanceSnapshot
    {
        public DateTime Timestamp { get; set; }
        public int TotalAgents { get; set; }
        public int ActiveAgents { get; set; }
        public int TotalTrades { get; set; }
        public double TotalPnL { get; set; }
        public double OverallWinRate { get; set; }
        public string BestPerformingAgent { get; set; } = string.Empty;
        public string WorstPerformingAgent { get; set; } = string.Empty;
    }

    /// <summary>
    /// Performance analytics status
    /// </summary>
    public class PerformanceAnalyticsStatus
    {
        public int TrackedAgentsCount { get; set; }
        public int TotalTradesAnalyzed { get; set; }
        public int AnalysisWindowHours { get; set; }
        public double OverallPnL { get; set; }
        public double OverallWinRate { get; set; }
        public string BestPerformingAgent { get; set; } = string.Empty;
        public DateTime LastAnalysisTime { get; set; }
        public bool PerformanceAlertsEnabled { get; set; }
    }

    #endregion
}
