using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Risk
{
    /// <summary>
    /// Risk Management Agent
    /// Monitors portfolio risk, enforces position limits, and manages stop-losses
    /// </summary>
    public class RiskManagerAgent : BaseAgent
    {
        #region Private Fields

        private Dictionary<string, PositionInfo> _positions = new Dictionary<string, PositionInfo>();
        private List<RiskEvent> _riskEvents = new List<RiskEvent>();
        private double _portfolioValue = 100000; // Starting portfolio value
        private double _maxDrawdownSeen = 0;

        #endregion

        #region Parameters

        private double MaxPortfolioRisk => (double)(Parameters.GetValueOrDefault("MaxPortfolioRisk", 0.02)); // 2%
        private double MaxPortfolioPositionSize => (double)(Parameters.GetValueOrDefault("MaxPositionSize", 0.10)); // 10% of portfolio
        private double StopLossPercent => (double)(Parameters.GetValueOrDefault("StopLossPercent", 0.02)); // 2%
        private double MaxDailyPortfolioLoss => (double)(Parameters.GetValueOrDefault("MaxDailyLoss", 0.05)); // 5%
        private int MonitoringInterval => (int)(Parameters.GetValueOrDefault("MonitoringIntervalMs", 3000)); // 3 seconds
        private double PortfolioValue
        {
            get => _portfolioValue;
            set
            {
                _portfolioValue = value;
                Parameters["PortfolioValue"] = value;
            }
        }

        #endregion

        #region Constructor

        public RiskManagerAgent() : base(
            "Risk Manager Agent",
            "Portfolio risk management and position monitoring",
            AgentType.Risk)
        {
        }

        #endregion

        #region BaseAgent Implementation

        protected override void InitializeDefaultParameters()
        {
            Parameters["MaxPortfolioRisk"] = 0.02;
            Parameters["MaxPositionSize"] = 0.10;
            Parameters["StopLossPercent"] = 0.02;
            Parameters["MaxDailyLoss"] = 0.05;
            Parameters["MonitoringIntervalMs"] = 3000;
            Parameters["PortfolioValue"] = 100000.0;
            
            // Set base agent risk parameters
            MaxPositionSize = 10000; // $10K max per position
            MaxDailyLoss = 5000; // $5K max daily loss
            RiskPerTrade = 0.01; // 1%
        }

        protected override async Task OnStartAsync()
        {
            Log("Starting Risk Manager Agent", LogLevel.Info);
            Log($"Portfolio Value: ${PortfolioValue:N0}", LogLevel.Info);
            Log($"Max Portfolio Risk: {MaxPortfolioRisk:P1}", LogLevel.Info);
            Log($"Max Position Size: {MaxPortfolioPositionSize:P1}", LogLevel.Info);
            
            await Task.CompletedTask;
        }

        protected override async Task OnStopAsync()
        {
            Log("Risk Manager Agent stopped", LogLevel.Info);
            
            // Log final risk report
            await GenerateRiskReport();
            
            await Task.CompletedTask;
        }

        protected override async Task MainLoop(CancellationToken cancellationToken)
        {
            Log("Starting risk monitoring loop", LogLevel.Info);

            while (!cancellationToken.IsCancellationRequested)
            {
                try
                {
                    if (Status == AgentStatus.Paused)
                    {
                        await Task.Delay(1000, cancellationToken);
                        continue;
                    }

                    // Monitor portfolio risk
                    await MonitorPortfolioRisk();

                    // Check position limits
                    await CheckPositionLimits();

                    // Update stop-losses
                    await UpdateStopLosses();

                    // Check for emergency stops
                    await CheckEmergencyConditions();

                    // Clean up old risk events
                    CleanupRiskEvents();

                    // Wait before next monitoring cycle
                    await Task.Delay(MonitoringInterval, cancellationToken);
                }
                catch (OperationCanceledException)
                {
                    Log("Risk monitoring loop cancelled", LogLevel.Info);
                    break;
                }
                catch (Exception ex)
                {
                    Log($"Error in risk monitoring loop: {ex.Message}", LogLevel.Error);
                    await Task.Delay(5000, cancellationToken);
                }
            }

            Log("Risk monitoring loop ended", LogLevel.Info);
        }

        #endregion

        #region Risk Management Methods

        private async Task MonitorPortfolioRisk()
        {
            var totalRisk = _positions.Values.Sum(p => Math.Abs(p.Value) * p.RiskFactor);
            var portfolioRisk = totalRisk / PortfolioValue;
            
            if (portfolioRisk > MaxPortfolioRisk)
            {
                var riskEvent = new RiskEvent
                {
                    Type = RiskEventType.ExcessivePortfolioRisk,
                    Message = $"Portfolio risk {portfolioRisk:P2} exceeds maximum {MaxPortfolioRisk:P2}",
                    Severity = RiskSeverity.High,
                    Timestamp = DateTime.UtcNow
                };
                
                await HandleRiskEvent(riskEvent);
            }
            
            Log($"Portfolio Risk: {portfolioRisk:P2} (Max: {MaxPortfolioRisk:P2})", LogLevel.Debug);
            
            await Task.CompletedTask;
        }

        private async Task CheckPositionLimits()
        {
            foreach (var position in _positions.Values)
            {
                var positionSize = Math.Abs(position.Value) / PortfolioValue;
                
                if (positionSize > MaxPortfolioPositionSize)
                {
                    var riskEvent = new RiskEvent
                    {
                        Type = RiskEventType.ExcessivePositionSize,
                        Message = $"Position {position.Symbol} size {positionSize:P2} exceeds maximum {MaxPortfolioPositionSize:P2}",
                        Severity = RiskSeverity.Medium,
                        Timestamp = DateTime.UtcNow,
                        Symbol = position.Symbol
                    };
                    
                    await HandleRiskEvent(riskEvent);
                }
            }
            
            await Task.CompletedTask;
        }

        private async Task UpdateStopLosses()
        {
            foreach (var position in _positions.Values.ToList())
            {
                var currentPrice = await GetCurrentPrice(position.Symbol);
                var stopLossPrice = CalculateStopLoss(position, currentPrice);
                
                if (ShouldTriggerStopLoss(position, currentPrice, stopLossPrice))
                {
                    var riskEvent = new RiskEvent
                    {
                        Type = RiskEventType.StopLossTriggered,
                        Message = $"Stop loss triggered for {position.Symbol} at {currentPrice:C}",
                        Severity = RiskSeverity.Medium,
                        Timestamp = DateTime.UtcNow,
                        Symbol = position.Symbol
                    };
                    
                    await HandleRiskEvent(riskEvent);
                    
                    // Send close signal
                    SendTradeSignal(position.Symbol, TradeAction.Close, currentPrice, position.Quantity, "Stop loss triggered");
                    
                    // Remove position
                    _positions.Remove(position.Symbol);
                }
            }
            
            await Task.CompletedTask;
        }

        private async Task CheckEmergencyConditions()
        {
            // Check for maximum daily loss
            var dailyPnL = CalculateDailyPnL();
            var dailyLossPercent = Math.Abs(dailyPnL) / PortfolioValue;
            
            if (dailyPnL < 0 && dailyLossPercent > MaxDailyPortfolioLoss)
            {
                var riskEvent = new RiskEvent
                {
                    Type = RiskEventType.MaxDailyLossExceeded,
                    Message = $"Daily loss {dailyLossPercent:P2} exceeds maximum {MaxDailyPortfolioLoss:P2}",
                    Severity = RiskSeverity.Critical,
                    Timestamp = DateTime.UtcNow
                };
                
                await HandleRiskEvent(riskEvent);
                
                // Trigger emergency stop
                await TriggerEmergencyStop();
            }
            
            await Task.CompletedTask;
        }

        private async Task HandleRiskEvent(RiskEvent riskEvent)
        {
            _riskEvents.Add(riskEvent);
            
            var logLevel = riskEvent.Severity switch
            {
                RiskSeverity.Low => LogLevel.Info,
                RiskSeverity.Medium => LogLevel.Warning,
                RiskSeverity.High => LogLevel.Error,
                RiskSeverity.Critical => LogLevel.Critical,
                _ => LogLevel.Warning
            };
            
            Log($"RISK EVENT: {riskEvent.Message}", logLevel);
            
            // Simulate performance impact based on risk event severity
            var performanceImpact = riskEvent.Severity switch
            {
                RiskSeverity.Low => -10,
                RiskSeverity.Medium => -25,
                RiskSeverity.High => -50,
                RiskSeverity.Critical => -100,
                _ => -25
            };
            
            UpdatePerformance(performanceImpact, false);
            
            await Task.CompletedTask;
        }

        private async Task TriggerEmergencyStop()
        {
            Log("EMERGENCY STOP TRIGGERED - Closing all positions", LogLevel.Critical);
            
            foreach (var position in _positions.Values.ToList())
            {
                var currentPrice = await GetCurrentPrice(position.Symbol);
                SendTradeSignal(position.Symbol, TradeAction.Close, currentPrice, position.Quantity, "Emergency stop");
            }
            
            _positions.Clear();
            await Task.CompletedTask;
        }

        #endregion

        #region Helper Methods

        private async Task<double> GetCurrentPrice(string symbol)
        {
            // Simulate getting current market price
            var random = new Random();
            var basePrice = symbol switch
            {
                "AAPL" => 150.0,
                "GOOGL" => 2500.0,
                "MSFT" => 300.0,
                "TSLA" => 200.0,
                _ => 100.0
            };
            
            return basePrice + (random.NextDouble() - 0.5) * 10;
        }

        private double CalculateStopLoss(PositionInfo position, double currentPrice)
        {
            if (position.IsLong)
            {
                return position.EntryPrice * (1 - StopLossPercent);
            }
            else
            {
                return position.EntryPrice * (1 + StopLossPercent);
            }
        }

        private bool ShouldTriggerStopLoss(PositionInfo position, double currentPrice, double stopLossPrice)
        {
            if (position.IsLong)
            {
                return currentPrice <= stopLossPrice;
            }
            else
            {
                return currentPrice >= stopLossPrice;
            }
        }

        private double CalculateDailyPnL()
        {
            return _positions.Values.Sum(p => p.UnrealizedPnL);
        }

        private void CleanupRiskEvents()
        {
            // Keep only the last 100 risk events
            if (_riskEvents.Count > 100)
            {
                _riskEvents = _riskEvents.TakeLast(100).ToList();
            }
        }

        private async Task GenerateRiskReport()
        {
            var report = new RiskReport
            {
                PortfolioValue = PortfolioValue,
                TotalPositions = _positions.Count,
                TotalRiskEvents = _riskEvents.Count,
                MaxDrawdownSeen = _maxDrawdownSeen,
                CriticalEvents = _riskEvents.Count(e => e.Severity == RiskSeverity.Critical),
                HighRiskEvents = _riskEvents.Count(e => e.Severity == RiskSeverity.High)
            };
            
            Log($"Risk Report - Portfolio: ${report.PortfolioValue:N0}, Positions: {report.TotalPositions}, Risk Events: {report.TotalRiskEvents}", LogLevel.Info);
            
            await Task.CompletedTask;
        }

        #endregion

        #region Public Methods

        /// <summary>
        /// Add or update a position for risk monitoring
        /// </summary>
        public void UpdatePosition(string symbol, double quantity, double entryPrice, bool isLong)
        {
            var position = new PositionInfo
            {
                Symbol = symbol,
                Quantity = Math.Abs(quantity),
                EntryPrice = entryPrice,
                IsLong = isLong,
                Value = Math.Abs(quantity) * entryPrice,
                RiskFactor = CalculateRiskFactor(symbol),
                EntryTime = DateTime.UtcNow
            };
            
            _positions[symbol] = position;
            Log($"Position updated: {symbol} - {quantity:F2} @ {entryPrice:C}", LogLevel.Info);
        }

        /// <summary>
        /// Remove a position from risk monitoring
        /// </summary>
        public void RemovePosition(string symbol)
        {
            if (_positions.Remove(symbol))
            {
                Log($"Position removed: {symbol}", LogLevel.Info);
            }
        }

        /// <summary>
        /// Get current risk metrics
        /// </summary>
        public RiskMetrics GetRiskMetrics()
        {
            var totalExposure = _positions.Values.Sum(p => p.Value);
            var totalRisk = _positions.Values.Sum(p => p.Value * p.RiskFactor);
            
            return new RiskMetrics
            {
                PortfolioValue = PortfolioValue,
                TotalExposure = totalExposure,
                ExposureRatio = totalExposure / PortfolioValue,
                TotalRisk = totalRisk,
                RiskRatio = totalRisk / PortfolioValue,
                PositionCount = _positions.Count,
                MaxDrawdown = _maxDrawdownSeen,
                RecentRiskEvents = _riskEvents.TakeLast(10).ToList()
            };
        }

        private double CalculateRiskFactor(string symbol)
        {
            // Simple risk factor based on symbol (in practice, this would use volatility, beta, etc.)
            return symbol switch
            {
                "AAPL" => 0.8,
                "GOOGL" => 1.0,
                "MSFT" => 0.9,
                "TSLA" => 1.5,
                _ => 1.0
            };
        }

        #endregion
    }

    #region Supporting Classes

    public class PositionInfo
    {
        public string Symbol { get; set; } = string.Empty;
        public double Quantity { get; set; }
        public double EntryPrice { get; set; }
        public bool IsLong { get; set; }
        public double Value { get; set; }
        public double RiskFactor { get; set; }
        public DateTime EntryTime { get; set; }
        public double UnrealizedPnL { get; set; }
    }

    public class RiskEvent
    {
        public RiskEventType Type { get; set; }
        public string Message { get; set; } = string.Empty;
        public RiskSeverity Severity { get; set; }
        public DateTime Timestamp { get; set; }
        public string? Symbol { get; set; }
    }

    public enum RiskEventType
    {
        ExcessivePortfolioRisk,
        ExcessivePositionSize,
        StopLossTriggered,
        MaxDailyLossExceeded,
        VolatilitySpike,
        MarginCall
    }

    public enum RiskSeverity
    {
        Low,
        Medium,
        High,
        Critical
    }

    public class RiskMetrics
    {
        public double PortfolioValue { get; set; }
        public double TotalExposure { get; set; }
        public double ExposureRatio { get; set; }
        public double TotalRisk { get; set; }
        public double RiskRatio { get; set; }
        public int PositionCount { get; set; }
        public double MaxDrawdown { get; set; }
        public List<RiskEvent> RecentRiskEvents { get; set; } = new List<RiskEvent>();
    }

    public class RiskReport
    {
        public double PortfolioValue { get; set; }
        public int TotalPositions { get; set; }
        public int TotalRiskEvents { get; set; }
        public double MaxDrawdownSeen { get; set; }
        public int CriticalEvents { get; set; }
        public int HighRiskEvents { get; set; }
    }

    #endregion
}
