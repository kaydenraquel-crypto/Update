using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Strategies
{
    /// <summary>
    /// RSI Overbought/Oversold Strategy Agent
    /// Uses Relative Strength Index to identify mean reversion opportunities
    /// </summary>
    public class RSIAgent : BaseAgent
    {
        #region Private Fields

        private List<double> _priceHistory = new List<double>();
        private List<double> _priceChanges = new List<double>();
        private List<double> _rsiHistory = new List<double>();
        private bool _hasLongPosition = false;
        private bool _hasShortPosition = false;
        private double _currentPrice = 150.0;
        private DateTime _lastSignalTime = DateTime.MinValue;

        #endregion

        #region Parameters

        private int RSIPeriod => (int)(Parameters.GetValueOrDefault("RSIPeriod", 14));
        private double OverboughtLevel => (double)(Parameters.GetValueOrDefault("OverboughtLevel", 70.0));
        private double OversoldLevel => (double)(Parameters.GetValueOrDefault("OversoldLevel", 30.0));
        private double PositionSize => (double)(Parameters.GetValueOrDefault("PositionSize", 100.0));
        private int UpdateInterval => (int)(Parameters.GetValueOrDefault("UpdateIntervalMs", 3000));
        private string Symbol => (string)(Parameters.GetValueOrDefault("Symbol", "BTCUSDT"));
        private int MinSignalInterval => (int)(Parameters.GetValueOrDefault("MinSignalIntervalMs", 30000)); // 30 seconds

        #endregion

        #region Constructor

        public RSIAgent() : base(
            "RSI Overbought/Oversold Agent",
            "RSI-based mean reversion strategy for identifying overbought and oversold conditions",
            AgentType.Strategy)
        {
        }

        #endregion

        #region BaseAgent Implementation

        protected override void InitializeDefaultParameters()
        {
            Parameters["RSIPeriod"] = 14;
            Parameters["OverboughtLevel"] = 70.0;
            Parameters["OversoldLevel"] = 30.0;
            Parameters["PositionSize"] = 100.0;
            Parameters["UpdateIntervalMs"] = 3000;
            Parameters["Symbol"] = "BTCUSDT";
            Parameters["MinSignalIntervalMs"] = 30000;

            // Risk management parameters
            MaxPositionSize = 1000;
            MaxDailyLoss = 300;
            RiskPerTrade = 0.015; // 1.5%
        }

        protected override async Task OnStartAsync()
        {
            Log($"Starting RSI Agent for {Symbol}", LogLevel.Info);
            Log($"RSI Period: {RSIPeriod}, Overbought: {OverboughtLevel}, Oversold: {OversoldLevel}", LogLevel.Info);

            // Initialize price history
            await InitializePriceHistory();
            
            await Task.CompletedTask;
        }

        protected override async Task OnStopAsync()
        {
            Log("RSI Agent stopped", LogLevel.Info);

            // Close any open positions
            if (_hasLongPosition || _hasShortPosition)
            {
                await ClosePositions();
            }

            await Task.CompletedTask;
        }

        protected override async Task MainLoop(CancellationToken cancellationToken)
        {
            Log("Starting RSI trading loop", LogLevel.Info);

            while (!cancellationToken.IsCancellationRequested)
            {
                try
                {
                    if (Status == AgentStatus.Paused)
                    {
                        await Task.Delay(1000, cancellationToken);
                        continue;
                    }

                    // Update price data
                    await UpdatePriceData();

                    // Calculate RSI
                    var rsi = CalculateRSI();

                    if (rsi.HasValue)
                    {
                        // Check for trading signals
                        await CheckRSISignals(rsi.Value);
                    }

                    // Wait before next update
                    await Task.Delay(UpdateInterval, cancellationToken);
                }
                catch (OperationCanceledException)
                {
                    Log("RSI loop cancelled", LogLevel.Info);
                    break;
                }
                catch (Exception ex)
                {
                    Log($"Error in RSI loop: {ex.Message}", LogLevel.Error);
                    await Task.Delay(5000, cancellationToken);
                }
            }

            Log("RSI trading loop ended", LogLevel.Info);
        }

        #endregion

        #region Private Methods

        private async Task InitializePriceHistory()
        {
            var random = new Random();
            var basePrice = 150.0;

            // Initialize with enough data for RSI calculation
            for (int i = 0; i < RSIPeriod + 20; i++)
            {
                var change = (random.NextDouble() - 0.5) * 4.0; // -2 to +2
                basePrice += change;
                _priceHistory.Add(basePrice);
                
                if (i > 0)
                {
                    _priceChanges.Add(basePrice - _priceHistory[i - 1]);
                }
            }

            _currentPrice = basePrice;
            Log($"Initialized price history with {_priceHistory.Count} data points", LogLevel.Info);

            await Task.CompletedTask;
        }

        private async Task UpdatePriceData()
        {
            var random = new Random();
            var change = (random.NextDouble() - 0.5) * 6.0; // -3 to +3 for more volatility

            var previousPrice = _currentPrice;
            _currentPrice += change;
            _priceHistory.Add(_currentPrice);
            _priceChanges.Add(_currentPrice - previousPrice);

            // Keep last 100 prices
            if (_priceHistory.Count > 100)
            {
                _priceHistory.RemoveAt(0);
                _priceChanges.RemoveAt(0);
            }

            Log($"Price updated: {_currentPrice:F2} (change: {change:+F2;-F2})", LogLevel.Debug);

            await Task.CompletedTask;
        }

        private double? CalculateRSI()
        {
            if (_priceChanges.Count < RSIPeriod)
            {
                return null;
            }

            var recentChanges = _priceChanges.TakeLast(RSIPeriod).ToList();
            var gains = recentChanges.Where(c => c > 0).Sum();
            var losses = Math.Abs(recentChanges.Where(c => c < 0).Sum());

            if (losses == 0)
            {
                return 100; // All gains
            }

            var avgGain = gains / RSIPeriod;
            var avgLoss = losses / RSIPeriod;
            var rs = avgGain / avgLoss;
            var rsi = 100 - (100 / (1 + rs));

            _rsiHistory.Add(rsi);
            if (_rsiHistory.Count > 50)
            {
                _rsiHistory.RemoveAt(0);
            }

            Log($"RSI calculated: {rsi:F1}", LogLevel.Debug);
            return rsi;
        }

        private async Task CheckRSISignals(double rsi)
        {
            var timeSinceLastSignal = DateTime.UtcNow - _lastSignalTime;
            
            if (timeSinceLastSignal.TotalMilliseconds < MinSignalInterval)
            {
                return; // Too soon for another signal
            }

            // Check for overbought condition (sell signal)
            if (rsi > OverboughtLevel && !_hasShortPosition)
            {
                await HandleOverboughtSignal(rsi);
            }
            // Check for oversold condition (buy signal)
            else if (rsi < OversoldLevel && !_hasLongPosition)
            {
                await HandleOversoldSignal(rsi);
            }
            // Check for RSI neutrality (close positions)
            else if (rsi > 40 && rsi < 60 && (_hasLongPosition || _hasShortPosition))
            {
                await HandleNeutralSignal(rsi);
            }
        }

        private async Task HandleOverboughtSignal(double rsi)
        {
            // Close long position if open
            if (_hasLongPosition)
            {
                await ClosePositions();
            }

            // Open short position
            var reason = $"RSI overbought: {rsi:F1} > {OverboughtLevel} - Mean reversion expected";
            SendTradeSignal(Symbol, TradeAction.Sell, _currentPrice, PositionSize, reason);

            _hasShortPosition = true;
            _hasLongPosition = false;
            _lastSignalTime = DateTime.UtcNow;

            Log($"SHORT signal: RSI overbought at {rsi:F1}", LogLevel.Info);

            // Simulate trade execution
            var simulatedPnL = (new Random().NextDouble() - 0.45) * 40; // Slight mean reversion bias
            UpdatePerformance(simulatedPnL, simulatedPnL > 0);
        }

        private async Task HandleOversoldSignal(double rsi)
        {
            // Close short position if open
            if (_hasShortPosition)
            {
                await ClosePositions();
            }

            // Open long position
            var reason = $"RSI oversold: {rsi:F1} < {OversoldLevel} - Mean reversion expected";
            SendTradeSignal(Symbol, TradeAction.Buy, _currentPrice, PositionSize, reason);

            _hasLongPosition = true;
            _hasShortPosition = false;
            _lastSignalTime = DateTime.UtcNow;

            Log($"LONG signal: RSI oversold at {rsi:F1}", LogLevel.Info);

            // Simulate trade execution
            var simulatedPnL = (new Random().NextDouble() - 0.35) * 50; // Better mean reversion bias
            UpdatePerformance(simulatedPnL, simulatedPnL > 0);
        }

        private async Task HandleNeutralSignal(double rsi)
        {
            var reason = $"RSI neutral zone: {rsi:F1} - Taking profits";
            
            if (_hasLongPosition)
            {
                SendTradeSignal(Symbol, TradeAction.Close, _currentPrice, PositionSize, reason);
                Log($"Closed LONG position: RSI neutral at {rsi:F1}", LogLevel.Info);
            }
            else if (_hasShortPosition)
            {
                SendTradeSignal(Symbol, TradeAction.Close, _currentPrice, PositionSize, reason);
                Log($"Closed SHORT position: RSI neutral at {rsi:F1}", LogLevel.Info);
            }

            _hasLongPosition = false;
            _hasShortPosition = false;
            _lastSignalTime = DateTime.UtcNow;

            await Task.CompletedTask;
        }

        private async Task ClosePositions()
        {
            if (_hasLongPosition)
            {
                SendTradeSignal(Symbol, TradeAction.Close, _currentPrice, PositionSize, "Closing long position");
                _hasLongPosition = false;
            }

            if (_hasShortPosition)
            {
                SendTradeSignal(Symbol, TradeAction.Close, _currentPrice, PositionSize, "Closing short position");
                _hasShortPosition = false;
            }

            await Task.CompletedTask;
        }

        protected override void OnParametersUpdated()
        {
            Log($"RSI parameters updated - Period: {RSIPeriod}, OB: {OverboughtLevel}, OS: {OversoldLevel}", LogLevel.Info);

            // Clear RSI history if period changed
            if (_rsiHistory.Count > 0)
            {
                _rsiHistory.Clear();
                Log("RSI history cleared due to parameter change", LogLevel.Info);
            }
        }

        #endregion

        #region Public Methods

        /// <summary>
        /// Get current RSI strategy status
        /// </summary>
        public RSIStatus GetStrategyStatus()
        {
            return new RSIStatus
            {
                Symbol = Symbol,
                CurrentPrice = _currentPrice,
                CurrentRSI = _rsiHistory.LastOrDefault(),
                OverboughtLevel = OverboughtLevel,
                OversoldLevel = OversoldLevel,
                HasLongPosition = _hasLongPosition,
                HasShortPosition = _hasShortPosition,
                RSIPeriod = RSIPeriod
            };
        }

        #endregion
    }

    /// <summary>
    /// RSI strategy status information
    /// </summary>
    public class RSIStatus
    {
        public string Symbol { get; set; } = string.Empty;
        public double CurrentPrice { get; set; }
        public double CurrentRSI { get; set; }
        public double OverboughtLevel { get; set; }
        public double OversoldLevel { get; set; }
        public bool HasLongPosition { get; set; }
        public bool HasShortPosition { get; set; }
        public int RSIPeriod { get; set; }
    }
}
