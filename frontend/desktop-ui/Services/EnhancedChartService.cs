using System;
using System.Collections.Generic;
using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Linq;
using System.Threading.Tasks;
using System.Windows.Threading;
using Microsoft.Extensions.Logging;
using Skender.Stock.Indicators;
using System.Windows;

namespace NovaSignalDesktop.Services
{
    /// <summary>
    /// Enhanced chart service with real-time streaming integration and advanced analytics
    /// </summary>
    public class EnhancedChartService : INotifyPropertyChanged, IDisposable
    {
        private readonly ILogger<EnhancedChartService> _logger;
        private readonly RealTimeStreamingService _streamingService;
        private readonly Dictionary<string, ChartDataManager> _chartDataManagers;
        private readonly DispatcherTimer _chartUpdateTimer;
        private bool _isRealTimeMode;
        private string _currentSymbol;
        private string _currentTimeframe = "15m";

        // Chart performance optimization
        private const int MaxDataPoints = 5000;
        private const int ChartUpdateInterval = 100; // ms
        private DateTime _lastChartUpdate = DateTime.MinValue;

        public event PropertyChangedEventHandler PropertyChanged;
        public event EventHandler<ChartDataUpdatedEventArgs> ChartDataUpdated;
        public event EventHandler<AlertEventArgs> TradingAlertGenerated;

        public bool IsRealTimeMode
        {
            get => _isRealTimeMode;
            set
            {
                if (_isRealTimeMode != value)
                {
                    _isRealTimeMode = value;
                    OnPropertyChanged(nameof(IsRealTimeMode));

                    if (value)
                    {
                        StartRealTimeMode();
                    }
                    else
                    {
                        StopRealTimeMode();
                    }
                }
            }
        }

        public string CurrentSymbol
        {
            get => _currentSymbol;
            set
            {
                if (_currentSymbol != value)
                {
                    _currentSymbol = value;
                    OnPropertyChanged(nameof(CurrentSymbol));
                    _ = OnSymbolChanged();
                }
            }
        }

        public string CurrentTimeframe
        {
            get => _currentTimeframe;
            set
            {
                if (_currentTimeframe != value)
                {
                    _currentTimeframe = value;
                    OnPropertyChanged(nameof(CurrentTimeframe));
                    _ = OnTimeframeChanged();
                }
            }
        }

        public ObservableCollection<string> AvailableSymbols { get; private set; }
        public ObservableCollection<string> AvailableTimeframes { get; private set; }

        public EnhancedChartService(RealTimeStreamingService streamingService,
                                  ILogger<EnhancedChartService> logger = null)
        {
            _streamingService = streamingService ?? throw new ArgumentNullException(nameof(streamingService));
            _logger = logger ?? Microsoft.Extensions.Logging.Abstractions.NullLogger<EnhancedChartService>.Instance;

            _chartDataManagers = new Dictionary<string, ChartDataManager>();

            // Initialize collections
            AvailableSymbols = new ObservableCollection<string>
            {
                "BTCUSDT", "ETHUSDT", "ADAUSDT", "DOTUSDT", "LINKUSDT",
                "AAPL", "MSFT", "GOOGL", "TSLA", "AMZN", "NVDA"
            };

            AvailableTimeframes = new ObservableCollection<string>
            {
                "1m", "5m", "15m", "1h", "4h", "1d"
            };

            // Setup chart update timer
            _chartUpdateTimer = new DispatcherTimer
            {
                Interval = TimeSpan.FromMilliseconds(ChartUpdateInterval)
            };
            _chartUpdateTimer.Tick += OnChartUpdateTimer;

            // Subscribe to streaming events
            _streamingService.TickDataReceived += OnTickDataReceived;
            _streamingService.HistoricalDataReceived += OnHistoricalDataReceived;
            _streamingService.IndicatorsReceived += OnIndicatorsReceived;
            _streamingService.AlertReceived += OnAlertReceived;

            _logger.LogInformation("Enhanced chart service initialized");
        }

        private async Task OnSymbolChanged()
        {
            if (string.IsNullOrEmpty(_currentSymbol))
                return;

            try
            {
                _logger.LogInformation("Symbol changed to: {Symbol}", _currentSymbol);

                // Get or create chart data manager for this symbol
                if (!_chartDataManagers.ContainsKey(_currentSymbol))
                {
                    _chartDataManagers[_currentSymbol] = new ChartDataManager(_currentSymbol, _logger);
                }

                // Subscribe to real-time data if in real-time mode
                if (_isRealTimeMode && _streamingService.IsConnected)
                {
                    await _streamingService.SubscribeToSymbolAsync(_currentSymbol);
                }

                // Request historical data
                await RequestHistoricalData();
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error handling symbol change to {Symbol}", _currentSymbol);
            }
        }

        private async Task OnTimeframeChanged()
        {
            if (string.IsNullOrEmpty(_currentSymbol))
                return;

            try
            {
                _logger.LogInformation("Timeframe changed to: {Timeframe} for {Symbol}", _currentTimeframe, _currentSymbol);

                // Request historical data for new timeframe
                await RequestHistoricalData();
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error handling timeframe change to {Timeframe}", _currentTimeframe);
            }
        }

        private async Task RequestHistoricalData()
        {
            if (string.IsNullOrEmpty(_currentSymbol) || !_streamingService.IsConnected)
                return;

            try
            {
                // Determine appropriate limit based on timeframe
                var limit = GetHistoricalDataLimit(_currentTimeframe);
                await _streamingService.RequestHistoricalDataAsync(_currentSymbol, _currentTimeframe, limit);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error requesting historical data for {Symbol}:{Timeframe}",
                               _currentSymbol, _currentTimeframe);
            }
        }

        private int GetHistoricalDataLimit(string timeframe)
        {
            return timeframe switch
            {
                "1m" => 1000,
                "5m" => 500,
                "15m" => 300,
                "1h" => 200,
                "4h" => 100,
                "1d" => 100,
                _ => 300
            };
        }

        private void StartRealTimeMode()
        {
            try
            {
                _chartUpdateTimer.Start();
                _logger.LogInformation("Real-time chart mode started");

                // Subscribe to current symbol if connected
                if (!string.IsNullOrEmpty(_currentSymbol) && _streamingService.IsConnected)
                {
                    _ = _streamingService.SubscribeToSymbolAsync(_currentSymbol);
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error starting real-time mode");
            }
        }

        private void StopRealTimeMode()
        {
            try
            {
                _chartUpdateTimer.Stop();
                _logger.LogInformation("Real-time chart mode stopped");
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error stopping real-time mode");
            }
        }

        private void OnTickDataReceived(object sender, MarketTickEventArgs e)
        {
            if (e.TickData.Symbol != _currentSymbol)
                return;

            try
            {
                var dataManager = GetDataManager(e.TickData.Symbol);
                dataManager.AddTickData(e.TickData);

                // Update indicators if provided
                if (e.Indicators != null)
                {
                    dataManager.UpdateIndicators(e.Indicators);
                }

                // Mark for chart update
                ScheduleChartUpdate();
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing tick data for {Symbol}", e.TickData.Symbol);
            }
        }

        private void OnHistoricalDataReceived(object sender, HistoricalDataEventArgs e)
        {
            if (e.Symbol != _currentSymbol || e.Timeframe != _currentTimeframe)
                return;

            try
            {
                var dataManager = GetDataManager(e.Symbol);
                dataManager.SetHistoricalData(e.Candles, e.Timeframe);

                // Immediately update chart
                UpdateChart();
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing historical data for {Symbol}:{Timeframe}",
                               e.Symbol, e.Timeframe);
            }
        }

        private void OnIndicatorsReceived(object sender, IndicatorsEventArgs e)
        {
            if (e.Indicators.Symbol != _currentSymbol)
                return;

            try
            {
                var dataManager = GetDataManager(e.Indicators.Symbol);
                dataManager.UpdateIndicators(e.Indicators);

                ScheduleChartUpdate();
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing indicators for {Symbol}", e.Indicators.Symbol);
            }
        }

        private void OnAlertReceived(object sender, AlertEventArgs e)
        {
            try
            {
                // Forward alert to subscribers
                TradingAlertGenerated?.Invoke(this, e);

                _logger.LogInformation("Trading alert for {Symbol}: {Message}",
                                     e.Alert.Symbol, e.Alert.Message);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing alert for {Symbol}", e.Alert.Symbol);
            }
        }

        private ChartDataManager GetDataManager(string symbol)
        {
            if (!_chartDataManagers.ContainsKey(symbol))
            {
                _chartDataManagers[symbol] = new ChartDataManager(symbol, _logger);
            }
            return _chartDataManagers[symbol];
        }

        private void ScheduleChartUpdate()
        {
            // Throttle chart updates to prevent excessive redraws
            if (!_isRealTimeMode || (DateTime.Now - _lastChartUpdate).TotalMilliseconds < ChartUpdateInterval)
                return;

            Application.Current.Dispatcher.BeginInvoke(DispatcherPriority.Background, new Action(UpdateChart));
        }

        private void OnChartUpdateTimer(object sender, EventArgs e)
        {
            UpdateChart();
        }

        private void UpdateChart()
        {
            try
            {
                if (string.IsNullOrEmpty(_currentSymbol))
                    return;

                var dataManager = GetDataManager(_currentSymbol);
                var chartData = dataManager.GetChartData(_currentTimeframe);

                if (chartData == null)
                    return;

                _lastChartUpdate = DateTime.Now;

                // Raise chart update event
                ChartDataUpdated?.Invoke(this, new ChartDataUpdatedEventArgs
                {
                    Symbol = _currentSymbol,
                    Timeframe = _currentTimeframe,
                    ChartData = chartData
                });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error updating chart for {Symbol}:{Timeframe}",
                               _currentSymbol, _currentTimeframe);
            }
        }

        public async Task<bool> AddSymbolAsync(string symbol)
        {
            try
            {
                if (!AvailableSymbols.Contains(symbol))
                {
                    AvailableSymbols.Add(symbol);
                    _logger.LogInformation("Added symbol: {Symbol}", symbol);
                }

                // Subscribe to real-time data if in real-time mode
                if (_isRealTimeMode && _streamingService.IsConnected)
                {
                    return await _streamingService.SubscribeToSymbolAsync(symbol);
                }

                return true;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error adding symbol: {Symbol}", symbol);
                return false;
            }
        }

        public async Task<bool> RemoveSymbolAsync(string symbol)
        {
            try
            {
                AvailableSymbols.Remove(symbol);
                _chartDataManagers.Remove(symbol);

                // Unsubscribe from real-time data
                await _streamingService.UnsubscribeFromSymbolAsync(symbol);

                _logger.LogInformation("Removed symbol: {Symbol}", symbol);
                return true;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error removing symbol: {Symbol}", symbol);
                return false;
            }
        }

        public ChartAnalytics GetChartAnalytics()
        {
            try
            {
                if (string.IsNullOrEmpty(_currentSymbol))
                    return null;

                var dataManager = GetDataManager(_currentSymbol);
                return dataManager.GetAnalytics();
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error getting chart analytics for {Symbol}", _currentSymbol);
                return null;
            }
        }

        public async Task SetPriceAlertAsync(double price, string alertType)
        {
            try
            {
                if (string.IsNullOrEmpty(_currentSymbol))
                    return;

                // This would integrate with the alert system in the streaming service
                _logger.LogInformation("Setting price alert for {Symbol}: {Price} ({Type})",
                                     _currentSymbol, price, alertType);

                // For now, just log the alert
                // In a full implementation, this would communicate with the backend
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error setting price alert for {Symbol}", _currentSymbol);
            }
        }

        protected virtual void OnPropertyChanged(string propertyName)
        {
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
        }

        public void Dispose()
        {
            _chartUpdateTimer?.Stop();

            // Unsubscribe from streaming events
            if (_streamingService != null)
            {
                _streamingService.TickDataReceived -= OnTickDataReceived;
                _streamingService.HistoricalDataReceived -= OnHistoricalDataReceived;
                _streamingService.IndicatorsReceived -= OnIndicatorsReceived;
                _streamingService.AlertReceived -= OnAlertReceived;
            }

            // Clean up data managers
            foreach (var dataManager in _chartDataManagers.Values)
            {
                dataManager.Dispose();
            }
            _chartDataManagers.Clear();

            _logger.LogInformation("Enhanced chart service disposed");
        }
    }

    /// <summary>
    /// Manages chart data for a specific symbol with multiple timeframes
    /// </summary>
    public class ChartDataManager : IDisposable
    {
        private readonly string _symbol;
        private readonly ILogger _logger;
        private readonly Dictionary<string, ObservableCollection<OHLCVData>> _historicalData;
        private readonly Dictionary<string, TechnicalIndicatorsData> _latestIndicators;
        private readonly Queue<MarketTickData> _recentTicks;
        private readonly object _dataLock = new object();

        public ChartDataManager(string symbol, ILogger logger)
        {
            _symbol = symbol;
            _logger = logger;
            _historicalData = new Dictionary<string, ObservableCollection<OHLCVData>>();
            _latestIndicators = new Dictionary<string, TechnicalIndicatorsData>();
            _recentTicks = new Queue<MarketTickData>();
        }

        public void AddTickData(MarketTickData tick)
        {
            lock (_dataLock)
            {
                _recentTicks.Enqueue(tick);

                // Keep only recent ticks (last 1000)
                while (_recentTicks.Count > 1000)
                {
                    _recentTicks.Dequeue();
                }
            }
        }

        public void SetHistoricalData(List<OHLCVData> candles, string timeframe)
        {
            lock (_dataLock)
            {
                if (!_historicalData.ContainsKey(timeframe))
                {
                    _historicalData[timeframe] = new ObservableCollection<OHLCVData>();
                }

                var collection = _historicalData[timeframe];
                collection.Clear();

                foreach (var candle in candles.OrderBy(c => c.Timestamp))
                {
                    collection.Add(candle);
                }

                // Limit data points for performance
                while (collection.Count > 5000)
                {
                    collection.RemoveAt(0);
                }
            }
        }

        public void UpdateIndicators(TechnicalIndicatorsData indicators)
        {
            lock (_dataLock)
            {
                _latestIndicators[_symbol] = indicators;
            }
        }

        public EnhancedChartData GetChartData(string timeframe)
        {
            lock (_dataLock)
            {
                var chartData = new EnhancedChartData
                {
                    Symbol = _symbol,
                    Timeframe = timeframe,
                    Timestamp = DateTime.Now
                };

                // Get historical OHLCV data
                if (_historicalData.ContainsKey(timeframe))
                {
                    chartData.HistoricalData = new List<OHLCVData>(_historicalData[timeframe]);
                }

                // Get latest indicators
                if (_latestIndicators.ContainsKey(_symbol))
                {
                    chartData.Indicators = _latestIndicators[_symbol];
                }

                // Get recent tick data
                chartData.RecentTicks = new List<MarketTickData>(_recentTicks);

                // Calculate additional metrics
                chartData.Analytics = CalculateAnalytics(chartData);

                return chartData;
            }
        }

        public ChartAnalytics GetAnalytics()
        {
            lock (_dataLock)
            {
                var analytics = new ChartAnalytics
                {
                    Symbol = _symbol,
                    Timestamp = DateTime.Now
                };

                // Calculate basic metrics from recent ticks
                if (_recentTicks.Any())
                {
                    var prices = _recentTicks.Select(t => t.Price).ToList();
                    var volumes = _recentTicks.Select(t => t.Volume).ToList();

                    analytics.CurrentPrice = prices.Last();
                    analytics.PriceChange24h = prices.Last() - prices.First();
                    analytics.PriceChangePercent24h = (analytics.PriceChange24h / prices.First()) * 100;
                    analytics.HighPrice24h = prices.Max();
                    analytics.LowPrice24h = prices.Min();
                    analytics.TotalVolume24h = volumes.Sum();
                    analytics.TickCount = _recentTicks.Count;
                }

                return analytics;
            }
        }

        private ChartAnalytics CalculateAnalytics(EnhancedChartData chartData)
        {
            var analytics = new ChartAnalytics
            {
                Symbol = _symbol,
                Timestamp = DateTime.Now
            };

            try
            {
                if (chartData.HistoricalData?.Any() == true)
                {
                    var candles = chartData.HistoricalData;
                    analytics.CandleCount = candles.Count;
                    analytics.CurrentPrice = candles.Last().Close;
                    analytics.HighPrice24h = candles.Max(c => c.High);
                    analytics.LowPrice24h = candles.Min(c => c.Low);
                    analytics.TotalVolume24h = candles.Sum(c => c.Volume);

                    if (candles.Count > 1)
                    {
                        var firstPrice = candles.First().Open;
                        var lastPrice = candles.Last().Close;
                        analytics.PriceChange24h = lastPrice - firstPrice;
                        analytics.PriceChangePercent24h = (analytics.PriceChange24h / firstPrice) * 100;
                    }
                }

                if (chartData.RecentTicks?.Any() == true)
                {
                    analytics.TickCount = chartData.RecentTicks.Count;
                }

                // Add indicator analysis
                if (chartData.Indicators != null)
                {
                    analytics.RSI = chartData.Indicators.RSI;
                    analytics.MACD = chartData.Indicators.MACD;

                    // Determine trend based on indicators
                    if (chartData.Indicators.RSI.HasValue)
                    {
                        if (chartData.Indicators.RSI > 70)
                            analytics.TrendSignal = "Overbought";
                        else if (chartData.Indicators.RSI < 30)
                            analytics.TrendSignal = "Oversold";
                        else
                            analytics.TrendSignal = "Neutral";
                    }
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error calculating analytics for {Symbol}", _symbol);
            }

            return analytics;
        }

        public void Dispose()
        {
            lock (_dataLock)
            {
                _historicalData.Clear();
                _latestIndicators.Clear();
                _recentTicks.Clear();
            }
        }
    }

    // Data classes
    public class EnhancedChartData
    {
        public string Symbol { get; set; }
        public string Timeframe { get; set; }
        public DateTime Timestamp { get; set; }
        public List<OHLCVData> HistoricalData { get; set; }
        public List<MarketTickData> RecentTicks { get; set; }
        public TechnicalIndicatorsData Indicators { get; set; }
        public ChartAnalytics Analytics { get; set; }
    }

    public class ChartAnalytics
    {
        public string Symbol { get; set; }
        public DateTime Timestamp { get; set; }
        public double CurrentPrice { get; set; }
        public double PriceChange24h { get; set; }
        public double PriceChangePercent24h { get; set; }
        public double HighPrice24h { get; set; }
        public double LowPrice24h { get; set; }
        public double TotalVolume24h { get; set; }
        public int CandleCount { get; set; }
        public int TickCount { get; set; }
        public double? RSI { get; set; }
        public double? MACD { get; set; }
        public string TrendSignal { get; set; }
    }

    public class ChartDataUpdatedEventArgs : EventArgs
    {
        public string Symbol { get; set; }
        public string Timeframe { get; set; }
        public EnhancedChartData ChartData { get; set; }
    }

}