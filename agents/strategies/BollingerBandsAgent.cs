using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Strategies
{
    /// <summary>
    /// Bollinger Bands Squeeze Strategy Agent
    /// Detects volatility breakouts when bands squeeze then expand
    /// </summary>
    public class BollingerBandsAgent : BaseAgent
    {
        #region Private Fields

        private List<double> _priceHistory = new List<double>();
        private List<BollingerBandData> _bandHistory = new List<BollingerBandData>();
        private bool _hasLongPosition = false;
        private bool _hasShortPosition = false;
        private double _currentPrice = 150.0;
        private DateTime _lastSignalTime = DateTime.MinValue;
        private bool _inSqueeze = false;

        #endregion

        #region Parameters

        private int Period => (int)(Parameters.GetValueOrDefault("Period", 20));
        private double StandardDeviations => (double)(Parameters.GetValueOrDefault("StandardDeviations", 2.0));
        private double SqueezeThreshold => (double)(Parameters.GetValueOrDefault("SqueezeThreshold", 0.05)); // 5% of price
        private double BreakoutThreshold => (double)(Parameters.GetValueOrDefault("BreakoutThreshold", 0.02)); // 2% beyond bands
        private double PositionSize => (double)(Parameters.GetValueOrDefault("PositionSize", 100.0));
        private int UpdateInterval => (int)(Parameters.GetValueOrDefault("UpdateIntervalMs", 4000));
        private string Symbol => (string)(Parameters.GetValueOrDefault("Symbol", "ETHUSDT"));
        private int MinSignalInterval => (int)(Parameters.GetValueOrDefault("MinSignalIntervalMs", 30000));

        #endregion

        #region Constructor

        public BollingerBandsAgent() : base(
            "Bollinger Bands Squeeze Agent",
            "Volatility breakout strategy based on Bollinger Band squeeze patterns",
            AgentType.Strategy)
        {
        }

        #endregion

        #region BaseAgent Implementation

        protected override void InitializeDefaultParameters()
        {
            Parameters["Period"] = 20;
            Parameters["StandardDeviations"] = 2.0;
            Parameters["SqueezeThreshold"] = 0.05;
            Parameters["BreakoutThreshold"] = 0.02;
            Parameters["PositionSize"] = 100.0;
            Parameters["UpdateIntervalMs"] = 4000;
            Parameters["Symbol"] = "ETHUSDT";
            Parameters["MinSignalIntervalMs"] = 30000;

            // Risk management parameters
            MaxPositionSize = 1200;
            MaxDailyLoss = 400;
            RiskPerTrade = 0.02; // 2%
        }

        protected override async Task OnStartAsync()
        {
            Log($"Starting Bollinger Bands Agent for {Symbol}", LogLevel.Info);
            Log($"Period: {Period}, StdDev: {StandardDeviations}, Squeeze Threshold: {SqueezeThreshold:P1}", LogLevel.Info);

            await InitializePriceHistory();
            await Task.CompletedTask;
        }

        protected override async Task OnStopAsync()
        {
            Log("Bollinger Bands Agent stopped", LogLevel.Info);

            if (_hasLongPosition || _hasShortPosition)
            {
                await ClosePositions();
            }

            await Task.CompletedTask;
        }

        protected override async Task MainLoop(CancellationToken cancellationToken)
        {
            Log("Starting Bollinger Bands trading loop", LogLevel.Info);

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

                    // Calculate Bollinger Bands
                    var bands = CalculateBollingerBands();

                    if (bands != null)
                    {
                        // Check for squeeze and breakout patterns
                        await AnalyzeBandPatterns(bands);
                    }

                    await Task.Delay(UpdateInterval, cancellationToken);
                }
                catch (OperationCanceledException)
                {
                    Log("Bollinger Bands loop cancelled", LogLevel.Info);
                    break;
                }
                catch (Exception ex)
                {
                    Log($"Error in Bollinger Bands loop: {ex.Message}", LogLevel.Error);
                    await Task.Delay(5000, cancellationToken);
                }
            }

            Log("Bollinger Bands trading loop ended", LogLevel.Info);
        }

        #endregion

        #region Private Methods

        private async Task InitializePriceHistory()
        {
            var random = new Random();
            var basePrice = 150.0;

            // Initialize with enough data for Bollinger Bands calculation
            for (int i = 0; i < Period + 20; i++)
            {
                var change = (random.NextDouble() - 0.5) * 3.0; // -1.5 to +1.5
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
            
            // Create some volatility cycles for more realistic squeeze patterns
            var volatility = Math.Sin(DateTime.Now.Millisecond / 1000.0 * Math.PI) * 2 + 3; // 1 to 5
            var change = (random.NextDouble() - 0.5) * volatility;

            _currentPrice += change;
            _priceHistory.Add(_currentPrice);

            // Keep last 100 prices
            if (_priceHistory.Count > 100)
            {
                _priceHistory.RemoveAt(0);
            }

            Log($"Price updated: {_currentPrice:F2} (volatility: {volatility:F1})", LogLevel.Debug);

            await Task.CompletedTask;
        }

        private BollingerBandData? CalculateBollingerBands()
        {
            if (_priceHistory.Count < Period)
            {
                return null;
            }

            var recentPrices = _priceHistory.TakeLast(Period).ToList();
            var sma = recentPrices.Average();
            
            // Calculate standard deviation
            var variance = recentPrices.Select(price => Math.Pow(price - sma, 2)).Sum() / Period;
            var stdDev = Math.Sqrt(variance);

            var upperBand = sma + (StandardDeviations * stdDev);
            var lowerBand = sma - (StandardDeviations * stdDev);
            var bandwidth = (upperBand - lowerBand) / sma; // Normalized bandwidth

            var bandData = new BollingerBandData
            {
                UpperBand = upperBand,
                MiddleBand = sma,
                LowerBand = lowerBand,
                CurrentPrice = _currentPrice,
                Bandwidth = bandwidth,
                Timestamp = DateTime.UtcNow
            };

            _bandHistory.Add(bandData);
            if (_bandHistory.Count > 50)
            {
                _bandHistory.RemoveAt(0);
            }

            Log($"BB: Upper:{upperBand:F2}, Mid:{sma:F2}, Lower:{lowerBand:F2}, BW:{bandwidth:P2}", LogLevel.Debug);

            return bandData;
        }

        private async Task AnalyzeBandPatterns(BollingerBandData currentBands)
        {
            var timeSinceLastSignal = DateTime.UtcNow - _lastSignalTime;
            
            if (timeSinceLastSignal.TotalMilliseconds < MinSignalInterval)
            {
                return;
            }

            // Check for squeeze condition
            await CheckSqueezePattern(currentBands);

            // Check for breakout signals
            if (_inSqueeze)
            {
                await CheckBreakoutSignals(currentBands);
            }

            // Check for band touch reversals
            await CheckBandTouchSignals(currentBands);
        }

        private async Task CheckSqueezePattern(BollingerBandData bands)
        {
            var wasInSqueeze = _inSqueeze;
            _inSqueeze = bands.Bandwidth < SqueezeThreshold;

            if (_inSqueeze && !wasInSqueeze)
            {
                Log($"SQUEEZE detected! Bandwidth: {bands.Bandwidth:P2} < {SqueezeThreshold:P2}", LogLevel.Info);
                
                // Close any existing positions during squeeze
                if (_hasLongPosition || _hasShortPosition)
                {
                    await ClosePositions();
                    Log("Closed positions due to squeeze - preparing for breakout", LogLevel.Info);
                }
            }
            else if (!_inSqueeze && wasInSqueeze)
            {
                Log($"Squeeze ENDED! Bandwidth expanded to {bands.Bandwidth:P2}", LogLevel.Info);
            }

            await Task.CompletedTask;
        }

        private async Task CheckBreakoutSignals(BollingerBandData bands)
        {
            var priceAboveUpper = _currentPrice > bands.UpperBand * (1 + BreakoutThreshold);
            var priceBelowLower = _currentPrice < bands.LowerBand * (1 - BreakoutThreshold);

            // Bullish breakout
            if (priceAboveUpper && !_hasLongPosition)
            {
                await HandleBullishBreakout(bands);
            }
            // Bearish breakout
            else if (priceBelowLower && !_hasShortPosition)
            {
                await HandleBearishBreakout(bands);
            }
        }

        private async Task CheckBandTouchSignals(BollingerBandData bands)
        {
            if (_inSqueeze) return; // Don't trade band touches during squeeze

            var upperTouchThreshold = bands.UpperBand * 0.999; // 0.1% below upper band
            var lowerTouchThreshold = bands.LowerBand * 1.001; // 0.1% above lower band

            // Price near upper band (potential reversal)
            if (_currentPrice >= upperTouchThreshold && !_hasShortPosition && !_hasLongPosition)
            {
                await HandleUpperBandTouch(bands);
            }
            // Price near lower band (potential reversal)
            else if (_currentPrice <= lowerTouchThreshold && !_hasLongPosition && !_hasShortPosition)
            {
                await HandleLowerBandTouch(bands);
            }
        }

        private async Task HandleBullishBreakout(BollingerBandData bands)
        {
            if (_hasShortPosition)
            {
                await ClosePositions();
            }

            var reason = $"Bullish breakout: Price {_currentPrice:F2} > Upper Band {bands.UpperBand:F2}";
            SendTradeSignal(Symbol, TradeAction.Buy, _currentPrice, PositionSize, reason);

            _hasLongPosition = true;
            _hasShortPosition = false;
            _lastSignalTime = DateTime.UtcNow;
            _inSqueeze = false; // Breakout ends squeeze

            Log($"LONG breakout signal at {_currentPrice:F2}", LogLevel.Info);

            // Breakout trades often have good momentum
            var simulatedPnL = (new Random().NextDouble() - 0.3) * 60; // Bullish bias
            UpdatePerformance(simulatedPnL, simulatedPnL > 0);
        }

        private async Task HandleBearishBreakout(BollingerBandData bands)
        {
            if (_hasLongPosition)
            {
                await ClosePositions();
            }

            var reason = $"Bearish breakout: Price {_currentPrice:F2} < Lower Band {bands.LowerBand:F2}";
            SendTradeSignal(Symbol, TradeAction.Sell, _currentPrice, PositionSize, reason);

            _hasShortPosition = true;
            _hasLongPosition = false;
            _lastSignalTime = DateTime.UtcNow;
            _inSqueeze = false; // Breakout ends squeeze

            Log($"SHORT breakout signal at {_currentPrice:F2}", LogLevel.Info);

            // Bearish breakouts can be strong but markets tend up
            var simulatedPnL = (new Random().NextDouble() - 0.4) * 55;
            UpdatePerformance(simulatedPnL, simulatedPnL > 0);
        }

        private async Task HandleUpperBandTouch(BollingerBandData bands)
        {
            var reason = $"Upper band touch reversal: Price {_currentPrice:F2} near {bands.UpperBand:F2}";
            SendTradeSignal(Symbol, TradeAction.Sell, _currentPrice, PositionSize * 0.7, reason); // Smaller position

            _hasShortPosition = true;
            _lastSignalTime = DateTime.UtcNow;

            Log($"SHORT signal on upper band touch", LogLevel.Info);

            // Band touch reversals are less reliable
            var simulatedPnL = (new Random().NextDouble() - 0.5) * 30;
            UpdatePerformance(simulatedPnL, simulatedPnL > 0);
        }

        private async Task HandleLowerBandTouch(BollingerBandData bands)
        {
            var reason = $"Lower band touch reversal: Price {_currentPrice:F2} near {bands.LowerBand:F2}";
            SendTradeSignal(Symbol, TradeAction.Buy, _currentPrice, PositionSize * 0.7, reason); // Smaller position

            _hasLongPosition = true;
            _lastSignalTime = DateTime.UtcNow;

            Log($"LONG signal on lower band touch", LogLevel.Info);

            // Mean reversion from lower band
            var simulatedPnL = (new Random().NextDouble() - 0.35) * 35; // Better odds
            UpdatePerformance(simulatedPnL, simulatedPnL > 0);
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
            Log($"Bollinger Bands parameters updated - Period: {Period}, StdDev: {StandardDeviations}", LogLevel.Info);

            // Clear band history if parameters changed
            if (_bandHistory.Count > 0)
            {
                _bandHistory.Clear();
                Log("Band history cleared due to parameter change", LogLevel.Info);
            }
        }

        #endregion

        #region Public Methods

        public BollingerBandsStatus GetStrategyStatus()
        {
            var latestBands = _bandHistory.LastOrDefault();
            return new BollingerBandsStatus
            {
                Symbol = Symbol,
                CurrentPrice = _currentPrice,
                UpperBand = latestBands?.UpperBand ?? 0,
                MiddleBand = latestBands?.MiddleBand ?? 0,
                LowerBand = latestBands?.LowerBand ?? 0,
                Bandwidth = latestBands?.Bandwidth ?? 0,
                InSqueeze = _inSqueeze,
                HasLongPosition = _hasLongPosition,
                HasShortPosition = _hasShortPosition,
                Period = Period,
                StandardDeviations = StandardDeviations
            };
        }

        #endregion
    }

    /// <summary>
    /// Bollinger Band data structure
    /// </summary>
    public class BollingerBandData
    {
        public double UpperBand { get; set; }
        public double MiddleBand { get; set; }
        public double LowerBand { get; set; }
        public double CurrentPrice { get; set; }
        public double Bandwidth { get; set; }
        public DateTime Timestamp { get; set; }
    }

    /// <summary>
    /// Bollinger Bands strategy status
    /// </summary>
    public class BollingerBandsStatus
    {
        public string Symbol { get; set; } = string.Empty;
        public double CurrentPrice { get; set; }
        public double UpperBand { get; set; }
        public double MiddleBand { get; set; }
        public double LowerBand { get; set; }
        public double Bandwidth { get; set; }
        public bool InSqueeze { get; set; }
        public bool HasLongPosition { get; set; }
        public bool HasShortPosition { get; set; }
        public int Period { get; set; }
        public double StandardDeviations { get; set; }
    }
}
