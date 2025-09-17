using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Strategies
{
    /// <summary>
    /// MACD Divergence Strategy Agent
    /// Advanced MACD analysis with divergence detection for momentum trading
    /// </summary>
    public class MACDAgent : BaseAgent
    {
        #region Private Fields

        private List<double> _priceHistory = new List<double>();
        private List<MACDData> _macdHistory = new List<MACDData>();
        private bool _hasLongPosition = false;
        private bool _hasShortPosition = false;
        private double _currentPrice = 150.0;
        private DateTime _lastSignalTime = DateTime.MinValue;

        #endregion

        #region Parameters

        private int FastPeriod => (int)(Parameters.GetValueOrDefault("FastPeriod", 12));
        private int SlowPeriod => (int)(Parameters.GetValueOrDefault("SlowPeriod", 26));
        private int SignalPeriod => (int)(Parameters.GetValueOrDefault("SignalPeriod", 9));
        private double PositionSize => (double)(Parameters.GetValueOrDefault("PositionSize", 100.0));
        private int UpdateInterval => (int)(Parameters.GetValueOrDefault("UpdateIntervalMs", 3500));
        private string Symbol => (string)(Parameters.GetValueOrDefault("Symbol", "AAPL"));
        private int MinSignalInterval => (int)(Parameters.GetValueOrDefault("MinSignalIntervalMs", 25000));
        private bool EnableDivergence => (bool)(Parameters.GetValueOrDefault("EnableDivergence", true));

        #endregion

        #region Constructor

        public MACDAgent() : base(
            "MACD Divergence Agent",
            "Advanced MACD strategy with momentum crossovers and divergence detection",
            AgentType.Strategy)
        {
        }

        #endregion

        #region BaseAgent Implementation

        protected override void InitializeDefaultParameters()
        {
            Parameters["FastPeriod"] = 12;
            Parameters["SlowPeriod"] = 26;
            Parameters["SignalPeriod"] = 9;
            Parameters["PositionSize"] = 100.0;
            Parameters["UpdateIntervalMs"] = 3500;
            Parameters["Symbol"] = "AAPL";
            Parameters["MinSignalIntervalMs"] = 25000;
            Parameters["EnableDivergence"] = true;

            // Risk management parameters
            MaxPositionSize = 800;
            MaxDailyLoss = 350;
            RiskPerTrade = 0.018; // 1.8%
        }

        protected override async Task OnStartAsync()
        {
            Log($"Starting MACD Agent for {Symbol}", LogLevel.Info);
            Log($"Fast: {FastPeriod}, Slow: {SlowPeriod}, Signal: {SignalPeriod}, Divergence: {EnableDivergence}", LogLevel.Info);

            await InitializePriceHistory();
            await Task.CompletedTask;
        }

        protected override async Task OnStopAsync()
        {
            Log("MACD Agent stopped", LogLevel.Info);

            if (_hasLongPosition || _hasShortPosition)
            {
                await ClosePositions();
            }

            await Task.CompletedTask;
        }

        protected override async Task MainLoop(CancellationToken cancellationToken)
        {
            Log("Starting MACD trading loop", LogLevel.Info);

            while (!cancellationToken.IsCancellationRequested)
            {
                try
                {
                    if (Status == AgentStatus.Paused)
                    {
                        await Task.Delay(1000, cancellationToken);
                        continue;
                    }

                    await UpdatePriceData();
                    var macdData = CalculateMACD();

                    if (macdData != null)
                    {
                        await AnalyzeMACDSignals(macdData);
                    }

                    await Task.Delay(UpdateInterval, cancellationToken);
                }
                catch (OperationCanceledException)
                {
                    Log("MACD loop cancelled", LogLevel.Info);
                    break;
                }
                catch (Exception ex)
                {
                    Log($"Error in MACD loop: {ex.Message}", LogLevel.Error);
                    await Task.Delay(5000, cancellationToken);
                }
            }

            Log("MACD trading loop ended", LogLevel.Info);
        }

        #endregion

        #region Private Methods

        private async Task InitializePriceHistory()
        {
            var random = new Random();
            var basePrice = 150.0;

            // Initialize with enough data for MACD calculation
            for (int i = 0; i < SlowPeriod + SignalPeriod + 15; i++)
            {
                var change = (random.NextDouble() - 0.5) * 3.5; // -1.75 to +1.75
                basePrice += change;
                _priceHistory.Add(basePrice);
            }

            _currentPrice = basePrice;
            Log($"Initialized price history with {_priceHistory.Count} data points", LogLevel.Info);

            await Task.CompletedTask;
        }

        private async Task UpdatePriceData()
        {
            var random = new Random();
            var change = (random.NextDouble() - 0.5) * 4.5; // -2.25 to +2.25

            _currentPrice += change;
            _priceHistory.Add(_currentPrice);

            // Keep last 100 prices
            if (_priceHistory.Count > 100)
            {
                _priceHistory.RemoveAt(0);
            }

            Log($"Price updated: {_currentPrice:F2} (change: {change:+F2;-F2})", LogLevel.Debug);

            await Task.CompletedTask;
        }

        private MACDData? CalculateMACD()
        {
            if (_priceHistory.Count < SlowPeriod + SignalPeriod)
            {
                return null;
            }

            // Calculate EMAs
            var fastEMA = CalculateEMA(_priceHistory, FastPeriod);
            var slowEMA = CalculateEMA(_priceHistory, SlowPeriod);

            if (fastEMA == 0 || slowEMA == 0) return null;

            var macdLine = fastEMA - slowEMA;

            // Calculate MACD signal line (EMA of MACD line)
            var macdSignal = 0.0;
            if (_macdHistory.Count >= SignalPeriod)
            {
                var macdValues = _macdHistory.TakeLast(SignalPeriod).Select(m => m.MACDLine).ToList();
                macdSignal = CalculateEMA(macdValues, SignalPeriod);
            }

            var histogram = macdLine - macdSignal;

            var macdData = new MACDData
            {
                Price = _currentPrice,
                MACDLine = macdLine,
                SignalLine = macdSignal,
                Histogram = histogram,
                Timestamp = DateTime.UtcNow
            };

            _macdHistory.Add(macdData);
            if (_macdHistory.Count > 50)
            {
                _macdHistory.RemoveAt(0);
            }

            Log($"MACD: {macdLine:F3}, Signal: {macdSignal:F3}, Histogram: {histogram:F3}", LogLevel.Debug);

            return macdData;
        }

        private double CalculateEMA(List<double> values, int period)
        {
            if (values.Count < period) return 0;

            var multiplier = 2.0 / (period + 1);
            var ema = values.Take(period).Average(); // Start with SMA

            for (int i = period; i < values.Count; i++)
            {
                ema = (values[i] * multiplier) + (ema * (1 - multiplier));
            }

            return ema;
        }

        private async Task AnalyzeMACDSignals(MACDData current)
        {
            var timeSinceLastSignal = DateTime.UtcNow - _lastSignalTime;
            
            if (timeSinceLastSignal.TotalMilliseconds < MinSignalInterval)
            {
                return;
            }

            if (_macdHistory.Count < 3) return; // Need history for crossovers

            var previous = _macdHistory[_macdHistory.Count - 2];
            
            // Check for MACD line crossovers
            await CheckMACDCrossovers(current, previous);

            // Check for histogram divergence if enabled
            if (EnableDivergence && _macdHistory.Count >= 10)
            {
                await CheckDivergenceSignals(current);
            }

            // Check for zero line crossovers
            await CheckZeroLineCrossovers(current, previous);
        }

        private async Task CheckMACDCrossovers(MACDData current, MACDData previous)
        {
            // Bullish crossover: MACD line crosses above signal line
            if (previous.MACDLine <= previous.SignalLine && current.MACDLine > current.SignalLine)
            {
                await HandleBullishCrossover(current);
            }
            // Bearish crossover: MACD line crosses below signal line
            else if (previous.MACDLine >= previous.SignalLine && current.MACDLine < current.SignalLine)
            {
                await HandleBearishCrossover(current);
            }
        }

        private async Task CheckZeroLineCrossovers(MACDData current, MACDData previous)
        {
            // MACD crosses above zero line - strong bullish
            if (previous.MACDLine <= 0 && current.MACDLine > 0 && !_hasLongPosition)
            {
                var reason = $"MACD zero line bullish crossover: {current.MACDLine:F3} > 0";
                await ExecuteTradeSignal(TradeAction.Buy, reason, 1.2); // Larger position
            }
            // MACD crosses below zero line - strong bearish
            else if (previous.MACDLine >= 0 && current.MACDLine < 0 && !_hasShortPosition)
            {
                var reason = $"MACD zero line bearish crossover: {current.MACDLine:F3} < 0";
                await ExecuteTradeSignal(TradeAction.Sell, reason, 1.2); // Larger position
            }
        }

        private async Task CheckDivergenceSignals(MACDData current)
        {
            var recentData = _macdHistory.TakeLast(10).ToList();
            
            // Check for bullish divergence (price makes lower low, MACD makes higher low)
            if (IsBullishDivergence(recentData) && !_hasLongPosition)
            {
                var reason = "Bullish divergence detected - price falling but MACD rising";
                await ExecuteTradeSignal(TradeAction.Buy, reason, 0.8); // Smaller position due to complexity
            }
            // Check for bearish divergence (price makes higher high, MACD makes lower high)
            else if (IsBearishDivergence(recentData) && !_hasShortPosition)
            {
                var reason = "Bearish divergence detected - price rising but MACD falling";
                await ExecuteTradeSignal(TradeAction.Sell, reason, 0.8); // Smaller position
            }
        }

        private bool IsBullishDivergence(List<MACDData> data)
        {
            if (data.Count < 6) return false;

            var recentPrices = data.Select(d => d.Price).ToList();
            var recentMACD = data.Select(d => d.MACDLine).ToList();

            // Simple divergence check: price trend down, MACD trend up
            var priceSlope = GetTrendSlope(recentPrices);
            var macdSlope = GetTrendSlope(recentMACD);

            return priceSlope < -0.5 && macdSlope > 0.1; // Price falling, MACD rising
        }

        private bool IsBearishDivergence(List<MACDData> data)
        {
            if (data.Count < 6) return false;

            var recentPrices = data.Select(d => d.Price).ToList();
            var recentMACD = data.Select(d => d.MACDLine).ToList();

            var priceSlope = GetTrendSlope(recentPrices);
            var macdSlope = GetTrendSlope(recentMACD);

            return priceSlope > 0.5 && macdSlope < -0.1; // Price rising, MACD falling
        }

        private double GetTrendSlope(List<double> values)
        {
            if (values.Count < 2) return 0;

            // Simple linear regression slope
            var n = values.Count;
            var sumX = 0.0;
            var sumY = values.Sum();
            var sumXY = 0.0;
            var sumX2 = 0.0;

            for (int i = 0; i < n; i++)
            {
                sumX += i;
                sumXY += i * values[i];
                sumX2 += i * i;
            }

            return (n * sumXY - sumX * sumY) / (n * sumX2 - sumX * sumX);
        }

        private async Task HandleBullishCrossover(MACDData current)
        {
            if (_hasShortPosition)
            {
                await ClosePositions();
            }

            var reason = $"Bullish MACD crossover: {current.MACDLine:F3} > {current.SignalLine:F3}";
            await ExecuteTradeSignal(TradeAction.Buy, reason, 1.0);
        }

        private async Task HandleBearishCrossover(MACDData current)
        {
            if (_hasLongPosition)
            {
                await ClosePositions();
            }

            var reason = $"Bearish MACD crossover: {current.MACDLine:F3} < {current.SignalLine:F3}";
            await ExecuteTradeSignal(TradeAction.Sell, reason, 1.0);
        }

        private async Task ExecuteTradeSignal(TradeAction action, string reason, double sizeMultiplier)
        {
            var adjustedSize = PositionSize * sizeMultiplier;
            
            SendTradeSignal(Symbol, action, _currentPrice, adjustedSize, reason);
            
            if (action == TradeAction.Buy)
            {
                _hasLongPosition = true;
                _hasShortPosition = false;
                Log($"LONG signal: {reason}", LogLevel.Info);

                // MACD signals can be strong momentum indicators
                var simulatedPnL = (new Random().NextDouble() - 0.35) * 50;
                UpdatePerformance(simulatedPnL, simulatedPnL > 0);
            }
            else if (action == TradeAction.Sell)
            {
                _hasShortPosition = true;
                _hasLongPosition = false;
                Log($"SHORT signal: {reason}", LogLevel.Info);

                var simulatedPnL = (new Random().NextDouble() - 0.45) * 45;
                UpdatePerformance(simulatedPnL, simulatedPnL > 0);
            }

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
            Log($"MACD parameters updated - Fast: {FastPeriod}, Slow: {SlowPeriod}, Signal: {SignalPeriod}", LogLevel.Info);

            // Clear MACD history if parameters changed
            if (_macdHistory.Count > 0)
            {
                _macdHistory.Clear();
                Log("MACD history cleared due to parameter change", LogLevel.Info);
            }
        }

        #endregion

        #region Public Methods

        public MACDStatus GetStrategyStatus()
        {
            var latestMACD = _macdHistory.LastOrDefault();
            return new MACDStatus
            {
                Symbol = Symbol,
                CurrentPrice = _currentPrice,
                MACDLine = latestMACD?.MACDLine ?? 0,
                SignalLine = latestMACD?.SignalLine ?? 0,
                Histogram = latestMACD?.Histogram ?? 0,
                HasLongPosition = _hasLongPosition,
                HasShortPosition = _hasShortPosition,
                FastPeriod = FastPeriod,
                SlowPeriod = SlowPeriod,
                SignalPeriod = SignalPeriod,
                DivergenceEnabled = EnableDivergence
            };
        }

        #endregion
    }

    /// <summary>
    /// MACD data structure
    /// </summary>
    public class MACDData
    {
        public double Price { get; set; }
        public double MACDLine { get; set; }
        public double SignalLine { get; set; }
        public double Histogram { get; set; }
        public DateTime Timestamp { get; set; }
    }

    /// <summary>
    /// MACD strategy status
    /// </summary>
    public class MACDStatus
    {
        public string Symbol { get; set; } = string.Empty;
        public double CurrentPrice { get; set; }
        public double MACDLine { get; set; }
        public double SignalLine { get; set; }
        public double Histogram { get; set; }
        public bool HasLongPosition { get; set; }
        public bool HasShortPosition { get; set; }
        public int FastPeriod { get; set; }
        public int SlowPeriod { get; set; }
        public int SignalPeriod { get; set; }
        public bool DivergenceEnabled { get; set; }
    }
}
