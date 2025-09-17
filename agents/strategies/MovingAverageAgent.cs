using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Strategies
{
    /// <summary>
    /// Moving Average Strategy Agent
    /// Implements a dual moving average crossover strategy for trend following
    /// </summary>
    public class MovingAverageAgent : BaseAgent
    {
        #region Private Fields

        private List<double> _priceHistory = new List<double>();
        private List<double> _fastMaHistory = new List<double>();
        private List<double> _slowMaHistory = new List<double>();
        private bool _isPositionLong = false;
        private bool _isPositionShort = false;
        private double _lastPrice = 0;
        private string _symbol = "AAPL";

        #endregion

        #region Parameters

        private int FastPeriod => (int)(Parameters.GetValueOrDefault("FastPeriod", 10));
        private int SlowPeriod => (int)(Parameters.GetValueOrDefault("SlowPeriod", 20));
        private double PositionSize => (double)(Parameters.GetValueOrDefault("PositionSize", 100.0));
        private int UpdateInterval => (int)(Parameters.GetValueOrDefault("UpdateIntervalMs", 5000)); // 5 seconds
        private string Symbol => (string)(Parameters.GetValueOrDefault("Symbol", "AAPL"));

        #endregion

        #region Constructor

        public MovingAverageAgent() : base(
            "Moving Average Agent",
            "Dual moving average crossover strategy for trend following",
            AgentType.Strategy)
        {
        }

        #endregion

        #region BaseAgent Implementation

        protected override void InitializeDefaultParameters()
        {
            Parameters["FastPeriod"] = 10;
            Parameters["SlowPeriod"] = 20;
            Parameters["PositionSize"] = 100.0;
            Parameters["UpdateIntervalMs"] = 5000;
            Parameters["Symbol"] = "AAPL";
            
            // Risk management parameters
            MaxPositionSize = 1000;
            MaxDailyLoss = 500;
            RiskPerTrade = 0.02;
        }

        protected override async Task OnStartAsync()
        {
            Log($"Starting Moving Average Agent for {Symbol}", LogLevel.Info);
            Log($"Fast MA: {FastPeriod}, Slow MA: {SlowPeriod}", LogLevel.Info);
            
            // Initialize price history with some sample data
            await InitializePriceHistory();
            
            await Task.CompletedTask;
        }

        protected override async Task OnStopAsync()
        {
            Log("Moving Average Agent stopped", LogLevel.Info);
            
            // Close any open positions
            if (_isPositionLong || _isPositionShort)
            {
                await ClosePosition();
            }
            
            await Task.CompletedTask;
        }

        protected override async Task MainLoop(CancellationToken cancellationToken)
        {
            Log("Starting main trading loop", LogLevel.Info);

            while (!cancellationToken.IsCancellationRequested)
            {
                try
                {
                    if (Status == AgentStatus.Paused)
                    {
                        await Task.Delay(1000, cancellationToken);
                        continue;
                    }

                    // Simulate getting new price data
                    await UpdatePriceData();

                    // Calculate moving averages
                    CalculateMovingAverages();

                    // Check for trading signals
                    await CheckTradingSignals();

                    // Wait before next update
                    await Task.Delay(UpdateInterval, cancellationToken);
                }
                catch (OperationCanceledException)
                {
                    Log("Main loop cancelled", LogLevel.Info);
                    break;
                }
                catch (Exception ex)
                {
                    Log($"Error in main loop: {ex.Message}", LogLevel.Error);
                    await Task.Delay(5000, cancellationToken); // Wait before retrying
                }
            }

            Log("Main trading loop ended", LogLevel.Info);
        }

        #endregion

        #region Private Methods

        private async Task InitializePriceHistory()
        {
            // Initialize with some sample price data for demonstration
            var random = new Random();
            var basePrice = 150.0;
            
            for (int i = 0; i < Math.Max(FastPeriod, SlowPeriod) + 10; i++)
            {
                var change = (random.NextDouble() - 0.5) * 2.0; // Random change between -1 and 1
                basePrice += change;
                _priceHistory.Add(basePrice);
            }
            
            _lastPrice = basePrice;
            Log($"Initialized price history with {_priceHistory.Count} data points", LogLevel.Info);
            
            await Task.CompletedTask;
        }

        private async Task UpdatePriceData()
        {
            // Simulate real-time price updates
            var random = new Random();
            var change = (random.NextDouble() - 0.5) * 3.0; // Random change between -1.5 and 1.5
            
            _lastPrice += change;
            _priceHistory.Add(_lastPrice);
            
            // Keep only the last 100 prices for efficiency
            if (_priceHistory.Count > 100)
            {
                _priceHistory.RemoveAt(0);
            }
            
            Log($"Price updated: {_lastPrice:F2}", LogLevel.Debug);
            
            await Task.CompletedTask;
        }

        private void CalculateMovingAverages()
        {
            if (_priceHistory.Count >= SlowPeriod)
            {
                // Calculate fast moving average
                var fastMa = _priceHistory.TakeLast(FastPeriod).Average();
                _fastMaHistory.Add(fastMa);
                
                // Calculate slow moving average
                var slowMa = _priceHistory.TakeLast(SlowPeriod).Average();
                _slowMaHistory.Add(slowMa);
                
                // Keep only the last 50 MA values
                if (_fastMaHistory.Count > 50) _fastMaHistory.RemoveAt(0);
                if (_slowMaHistory.Count > 50) _slowMaHistory.RemoveAt(0);
                
                Log($"MA Update - Fast: {fastMa:F2}, Slow: {slowMa:F2}", LogLevel.Debug);
            }
        }

        private async Task CheckTradingSignals()
        {
            if (_fastMaHistory.Count < 2 || _slowMaHistory.Count < 2)
            {
                return; // Not enough data for crossover detection
            }

            var currentFastMa = _fastMaHistory.Last();
            var previousFastMa = _fastMaHistory[_fastMaHistory.Count - 2];
            var currentSlowMa = _slowMaHistory.Last();
            var previousSlowMa = _slowMaHistory[_slowMaHistory.Count - 2];

            // Check for bullish crossover (fast MA crosses above slow MA)
            if (previousFastMa <= previousSlowMa && currentFastMa > currentSlowMa)
            {
                await HandleBullishSignal();
            }
            // Check for bearish crossover (fast MA crosses below slow MA)
            else if (previousFastMa >= previousSlowMa && currentFastMa < currentSlowMa)
            {
                await HandleBearishSignal();
            }
        }

        private async Task HandleBullishSignal()
        {
            if (!_isPositionLong)
            {
                // Close short position if open
                if (_isPositionShort)
                {
                    await ClosePosition();
                }

                // Open long position
                var reason = $"Bullish crossover: Fast MA ({_fastMaHistory.Last():F2}) > Slow MA ({_slowMaHistory.Last():F2})";
                SendTradeSignal(Symbol, TradeAction.Buy, _lastPrice, PositionSize, reason);
                
                _isPositionLong = true;
                _isPositionShort = false;
                
                Log($"LONG signal generated at {_lastPrice:F2}", LogLevel.Info);
                
                // Simulate trade execution with some random P&L
                var simulatedPnL = (new Random().NextDouble() - 0.4) * 50; // Slight bullish bias
                UpdatePerformance(simulatedPnL, simulatedPnL > 0);
            }
        }

        private async Task HandleBearishSignal()
        {
            if (!_isPositionShort)
            {
                // Close long position if open
                if (_isPositionLong)
                {
                    await ClosePosition();
                }

                // Open short position
                var reason = $"Bearish crossover: Fast MA ({_fastMaHistory.Last():F2}) < Slow MA ({_slowMaHistory.Last():F2})";
                SendTradeSignal(Symbol, TradeAction.Sell, _lastPrice, PositionSize, reason);
                
                _isPositionShort = true;
                _isPositionLong = false;
                
                Log($"SHORT signal generated at {_lastPrice:F2}", LogLevel.Info);
                
                // Simulate trade execution with some random P&L
                var simulatedPnL = (new Random().NextDouble() - 0.4) * 50; // Slight bullish bias (market tends to go up)
                UpdatePerformance(simulatedPnL, simulatedPnL > 0);
            }
        }

        private async Task ClosePosition()
        {
            if (_isPositionLong)
            {
                SendTradeSignal(Symbol, TradeAction.Close, _lastPrice, PositionSize, "Closing long position");
                Log($"Closed LONG position at {_lastPrice:F2}", LogLevel.Info);
                _isPositionLong = false;
            }
            else if (_isPositionShort)
            {
                SendTradeSignal(Symbol, TradeAction.Close, _lastPrice, PositionSize, "Closing short position");
                Log($"Closed SHORT position at {_lastPrice:F2}", LogLevel.Info);
                _isPositionShort = false;
            }
            
            await Task.CompletedTask;
        }

        protected override void OnParametersUpdated()
        {
            // Handle parameter updates
            _symbol = Symbol;
            Log($"Parameters updated - Symbol: {_symbol}, Fast: {FastPeriod}, Slow: {SlowPeriod}", LogLevel.Info);
            
            // Clear history if periods changed to recalculate
            if (_fastMaHistory.Count > 0)
            {
                _fastMaHistory.Clear();
                _slowMaHistory.Clear();
                Log("MA history cleared due to parameter change", LogLevel.Info);
            }
        }

        #endregion

        #region Public Methods

        /// <summary>
        /// Get current strategy status
        /// </summary>
        public MovingAverageStatus GetStrategyStatus()
        {
            return new MovingAverageStatus
            {
                Symbol = Symbol,
                CurrentPrice = _lastPrice,
                FastMA = _fastMaHistory.LastOrDefault(),
                SlowMA = _slowMaHistory.LastOrDefault(),
                IsLong = _isPositionLong,
                IsShort = _isPositionShort,
                FastPeriod = FastPeriod,
                SlowPeriod = SlowPeriod
            };
        }

        #endregion
    }

    /// <summary>
    /// Strategy-specific status information
    /// </summary>
    public class MovingAverageStatus
    {
        public string Symbol { get; set; } = string.Empty;
        public double CurrentPrice { get; set; }
        public double FastMA { get; set; }
        public double SlowMA { get; set; }
        public bool IsLong { get; set; }
        public bool IsShort { get; set; }
        public int FastPeriod { get; set; }
        public int SlowPeriod { get; set; }
    }
}
