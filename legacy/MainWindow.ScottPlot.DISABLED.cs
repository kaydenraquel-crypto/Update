// LEGACY: This file contained ScottPlot-based charts and is disabled.
// The desktop app now uses WebView2 + ChartNova (Lightweight Charts).
// Keeping this here for reference; it is not included in any project.
using System.Collections.ObjectModel;
using System.ComponentModel;
using System.Text;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Threading;
using Microsoft.AspNetCore.SignalR.Client;
using Newtonsoft.Json;
using ScottPlot;
using System.Net.Http;

namespace NovaSignalDesktop;

/// <summary>
/// Main trading interface for NovaSignal Desktop
/// </summary>
public partial class MainWindow : Window, INotifyPropertyChanged
{
    private HubConnection? _hubConnection;
    private DispatcherTimer _updateTimer;
    private Random _random = new Random();
    private HttpClient _httpClient = new HttpClient();
    
    // AI Prediction data
    private string _aiPrediction = "Loading...";
    public string AIPrediction 
    { 
        get => _aiPrediction; 
        set { _aiPrediction = value; OnPropertyChanged(); }
    }
    
    // Data collections for charts
    private List<OHLC> _priceData = new List<OHLC>();
    private List<OHLC> _heikinAshiData = new List<OHLC>();
    private List<double> _volumeData = new List<double>();
    private List<double> _rsiData = new List<double>();
    
    // Current timeframe and chart type
    private string _currentTimeframe = "15m";
    private string _currentChartType = "Candlestick";
    private Button? _selectedTimeframeButton;
    
    // Indicator toggle states
    private Dictionary<string, bool> _indicatorStates = new Dictionary<string, bool>
    {
        ["SMA20"] = true,
        ["SMA50"] = true, 
        ["EMA21"] = true,
        ["BollingerBands"] = true,
        ["VWAP"] = false,
        ["ParabolicSAR"] = false,
        ["RSI"] = true,
        ["MACD"] = true,
        ["Stochastic"] = false,
        ["WilliamsR"] = false,
        ["CCI"] = false,
        ["Momentum"] = false,
        ["ATR"] = false,
        ["OBV"] = false,
        ["ROC"] = false
    };
    
    // SuperNova Chat integration
    private List<SuperNovaChartAnnotation> _superNovaAnnotations = new List<SuperNovaChartAnnotation>();
    
    // Observable collections for UI binding
    public ObservableCollection<PositionData> Positions { get; set; } = new ObservableCollection<PositionData>();
    public ObservableCollection<AgentStatusDisplay> AgentStatuses { get; set; } = new ObservableCollection<AgentStatusDisplay>();
    
    // Properties for data binding
    private string _currentPrice = "$0.00";
    public string CurrentPrice 
    { 
        get => _currentPrice; 
        set { _currentPrice = value; OnPropertyChanged(); }
    }
    
    private string _priceChange = "+0.00%";
    public string PriceChange 
    { 
        get => _priceChange; 
        set { _priceChange = value; OnPropertyChanged(); }
    }
    
    private bool _isConnected = false;
    public bool IsConnected 
    { 
        get => _isConnected; 
        set { _isConnected = value; OnPropertyChanged(); }
    }

    public MainWindow()
    {
        InitializeComponent();
        DataContext = this;
        
        // Initialize charts
        InitializeCharts();
        InitializeIndicatorCharts();
        InitializeVolumeChart();
        
        // Initialize sample data
        InitializeSampleData();
        
        // Setup update timer for real-time simulation
        _updateTimer = new DispatcherTimer();
        _updateTimer.Interval = TimeSpan.FromMilliseconds(500);
        _updateTimer.Tick += UpdateTimer_Tick;
        _updateTimer.Start();
        
        // Initialize SignalR connection (commented out for now)
        // _ = InitializeSignalRConnection();
        
        
        // Initialize SuperNova Chat
        InitializeSuperNovaChat();
        
        Loaded += MainWindow_Loaded;
        Closing += MainWindow_Closing;
    }
    
    private void InitializeCharts()
    {
        // Configure price chart with proper dark theme
        PriceChart.Plot.Axes.Color(ScottPlot.Colors.White);
        PriceChart.Plot.FigureBackground.Color = ScottPlot.Color.FromHex("#21262D");
        PriceChart.Plot.DataBackground.Color = ScottPlot.Color.FromHex("#21262D");
        PriceChart.Plot.Grid.MajorLineColor = ScottPlot.Color.FromHex("#30363D");
        PriceChart.Plot.Grid.MinorLineColor = ScottPlot.Color.FromHex("#161B22");
        
        // Set up right axis as primary Y axis from the start
        PriceChart.Plot.Axes.Right.IsVisible = true;
        PriceChart.Plot.Axes.Left.IsVisible = false;
        PriceChart.Plot.Axes.Right.Label.Text = "Price ($)";
    }
    
    private void InitializeIndicatorCharts()
    {
        // Configure RSI Chart
        RSIChart.Plot.Axes.Color(ScottPlot.Colors.White);
        RSIChart.Plot.FigureBackground.Color = ScottPlot.Color.FromHex("#21262D");
        RSIChart.Plot.DataBackground.Color = ScottPlot.Color.FromHex("#21262D");
        RSIChart.Plot.Grid.MajorLineColor = ScottPlot.Color.FromHex("#30363D");
        RSIChart.Plot.Grid.MinorLineColor = ScottPlot.Color.FromHex("#161B22");
        RSIChart.Plot.Axes.Right.IsVisible = true;
        RSIChart.Plot.Axes.Left.IsVisible = false;
        RSIChart.Plot.Axes.Right.Label.Text = "RSI";
        
        // Add RSI reference lines (30 and 70)
        var rsiLow = RSIChart.Plot.Add.HorizontalLine(30);
        rsiLow.Color = ScottPlot.Colors.Red.WithAlpha(0.5);
        var rsiHigh = RSIChart.Plot.Add.HorizontalLine(70);
        rsiHigh.Color = ScottPlot.Colors.Red.WithAlpha(0.5);
        var rsiMid = RSIChart.Plot.Add.HorizontalLine(50);
        rsiMid.Color = ScottPlot.Colors.Gray.WithAlpha(0.3);
        RSIChart.Plot.Axes.SetLimitsY(0, 100);
        
        // Configure MACD Chart  
        MACDChart.Plot.Axes.Color(ScottPlot.Colors.White);
        MACDChart.Plot.FigureBackground.Color = ScottPlot.Color.FromHex("#21262D");
        MACDChart.Plot.DataBackground.Color = ScottPlot.Color.FromHex("#21262D");
        MACDChart.Plot.Grid.MajorLineColor = ScottPlot.Color.FromHex("#30363D");
        MACDChart.Plot.Grid.MinorLineColor = ScottPlot.Color.FromHex("#161B22");
        MACDChart.Plot.Axes.Right.IsVisible = true;
        MACDChart.Plot.Axes.Left.IsVisible = false;
        MACDChart.Plot.Axes.Right.Label.Text = "MACD";
        
        // Add MACD zero line
        var macdZero = MACDChart.Plot.Add.HorizontalLine(0);
        macdZero.Color = ScottPlot.Colors.Gray.WithAlpha(0.5);
    }
    
    private void InitializeVolumeChart()
    {
        // Configure Volume Chart
        VolumeChart.Plot.Axes.Color(ScottPlot.Colors.White);
        VolumeChart.Plot.FigureBackground.Color = ScottPlot.Color.FromHex("#21262D");
        VolumeChart.Plot.DataBackground.Color = ScottPlot.Color.FromHex("#21262D");
        VolumeChart.Plot.Grid.MajorLineColor = ScottPlot.Color.FromHex("#30363D");
        VolumeChart.Plot.Grid.MinorLineColor = ScottPlot.Color.FromHex("#161B22");
        VolumeChart.Plot.Axes.Right.IsVisible = true;
        VolumeChart.Plot.Axes.Left.IsVisible = false;
        VolumeChart.Plot.Axes.Right.Label.Text = "Volume";
        VolumeChart.Plot.Axes.Top.IsVisible = false;
    }
    
    private void InitializeSampleData()
    {
        // Generate sample price data
        DateTime startTime = DateTime.Now.AddHours(-24);
        double basePrice = 45000.0;
        
        for (int i = 0; i < 100; i++)
        {
            double volatility = _random.NextDouble() * 1000 - 500;
            double open = basePrice + volatility;
            double close = open + (_random.NextDouble() * 400 - 200);
            double high = Math.Max(open, close) + (_random.NextDouble() * 200);
            double low = Math.Min(open, close) - (_random.NextDouble() * 200);
            
            _priceData.Add(new OHLC(open, high, low, close, startTime.AddMinutes(i * 15), TimeSpan.FromMinutes(15)));
            _volumeData.Add(_random.NextDouble() * 1000000);
            _rsiData.Add(_random.NextDouble() * 100);
            
            basePrice = close;
        }
        
        // Add sample positions
        Positions.Add(new PositionData { Symbol = "BTCUSDT", Side = "LONG", Size = "0.5", PnL = "+$1,250" });
        Positions.Add(new PositionData { Symbol = "ETHUSDT", Side = "SHORT", Size = "2.0", PnL = "-$350" });
        
        // Add sample agent statuses
        AgentStatuses.Add(new AgentStatusDisplay { Name = "Supervisor-001", Status = "Active", Color = "#27AE60" });
        AgentStatuses.Add(new AgentStatusDisplay { Name = "Analyzer-001", Status = "Busy", Color = "#F39C12" });
        AgentStatuses.Add(new AgentStatusDisplay { Name = "Trader-001", Status = "Active", Color = "#27AE60" });
        AgentStatuses.Add(new AgentStatusDisplay { Name = "Monitor-001", Status = "Error", Color = "#E74C3C" });
        
        UpdateCharts();
        UpdateVolumeChart();
        UpdateIndicatorCharts();
    }
    
    private void UpdateCharts()
    {
        // Clear existing plots
        PriceChart.Plot.Clear();
        
        if (_priceData.Count > 0)
        {
            // Add main chart based on selected type
            switch (_currentChartType)
            {
                case "Candlestick":
                    var candlesticks = PriceChart.Plot.Add.Candlestick(_priceData.ToArray());
                    candlesticks.Axes.YAxis = PriceChart.Plot.Axes.Right;
                    break;
                    
                case "Heikin-Ashi":
                    if (_heikinAshiData.Count > 0)
                    {
                        var haCandlesticks = PriceChart.Plot.Add.Candlestick(_heikinAshiData.ToArray());
                        haCandlesticks.Axes.YAxis = PriceChart.Plot.Axes.Right;
                        // Heikin-Ashi specific styling
                        haCandlesticks.RisingColor = ScottPlot.Colors.LimeGreen;
                        haCandlesticks.FallingColor = ScottPlot.Colors.Red;
                    }
                    break;
                    
                case "Line":
                    double[] closePrices = _priceData.Select(x => x.Close).ToArray();
                    DateTime[] times = _priceData.Select(x => x.DateTime).ToArray();
                    var lineChart = PriceChart.Plot.Add.Scatter(times, closePrices);
                    lineChart.Axes.YAxis = PriceChart.Plot.Axes.Right;
                    lineChart.Color = ScottPlot.Colors.Cyan;
                    lineChart.LineWidth = 2;
                    lineChart.MarkerSize = 0;
                    break;
                    
                case "OHLC":
                    // OHLC bars implementation would go here
                    // For now, fall back to candlesticks
                    var ohlcChart = PriceChart.Plot.Add.Candlestick(_priceData.ToArray());
                    ohlcChart.Axes.YAxis = PriceChart.Plot.Axes.Right;
                    break;
            }
            
            // Add technical indicators (only if toggled on)
            if (_priceData.Count > 26) // Need enough data for all indicators
            {
                double[] closes = _priceData.Select(x => x.Close).ToArray();
                
                // Moving Averages (MA20 and MA50)
                if (_indicatorStates["SMA20"] && _priceData.Count > 20)
                {
                    double[] ma20 = CalculateMovingAverage(closes, 20);
                    DateTime[] ma20Times = _priceData.Skip(19).Select(x => x.DateTime).ToArray();
                    
                    var ma20Plot = PriceChart.Plot.Add.Scatter(ma20Times, ma20);
                    ma20Plot.Axes.YAxis = PriceChart.Plot.Axes.Right;
                    ma20Plot.Color = ScottPlot.Colors.Orange;
                    ma20Plot.LineWidth = 2;
                    ma20Plot.MarkerSize = 0;
                    ma20Plot.LegendText = "SMA(20)";
                }
                
                if (_indicatorStates["SMA50"] && _priceData.Count > 50)
                {
                    double[] ma50 = CalculateMovingAverage(closes, 50);
                    DateTime[] ma50Times = _priceData.Skip(49).Select(x => x.DateTime).ToArray();
                    
                    var ma50Plot = PriceChart.Plot.Add.Scatter(ma50Times, ma50);
                    ma50Plot.Axes.YAxis = PriceChart.Plot.Axes.Right;
                    ma50Plot.Color = ScottPlot.Colors.Purple;
                    ma50Plot.LineWidth = 2;
                    ma50Plot.MarkerSize = 0;
                    ma50Plot.LegendText = "SMA(50)";
                }
                
                // Bollinger Bands
                if (_indicatorStates["BollingerBands"] && _priceData.Count > 20)
                {
                    var (bbUpper, bbMiddle, bbLower) = CalculateBollingerBands(closes, 20, 2.0);
                    DateTime[] bbTimes = _priceData.Skip(19).Select(x => x.DateTime).ToArray();
                    
                    if (bbUpper.Length > 0)
                    {
                        var upperBand = PriceChart.Plot.Add.Scatter(bbTimes, bbUpper);
                        upperBand.Axes.YAxis = PriceChart.Plot.Axes.Right;
                        upperBand.Color = ScottPlot.Colors.LightBlue.WithAlpha(0.6);
                        upperBand.LineWidth = 1;
                        upperBand.MarkerSize = 0;
                        upperBand.LegendText = "BB Upper";
                        
                        var lowerBand = PriceChart.Plot.Add.Scatter(bbTimes, bbLower);
                        lowerBand.Axes.YAxis = PriceChart.Plot.Axes.Right;
                        lowerBand.Color = ScottPlot.Colors.LightBlue.WithAlpha(0.6);
                        lowerBand.LineWidth = 1;
                        lowerBand.MarkerSize = 0;
                        lowerBand.LegendText = "BB Lower";
                        
                        var middleBand = PriceChart.Plot.Add.Scatter(bbTimes, bbMiddle);
                        middleBand.Axes.YAxis = PriceChart.Plot.Axes.Right;
                        middleBand.Color = ScottPlot.Colors.LightBlue.WithAlpha(0.8);
                        middleBand.LineWidth = 1;
                        middleBand.MarkerSize = 0;
                        middleBand.LegendText = "BB Middle";
                    }
                }
                
                // EMA (Exponential Moving Average)
                if (_indicatorStates["EMA21"] && _priceData.Count > 21)
                {
                    double[] ema21 = CalculateEMA(closes, 21);
                    DateTime[] emaTimes = _priceData.Skip(21).Select(x => x.DateTime).ToArray();
                    
                    if (ema21.Length > 0 && ema21.Length == emaTimes.Length)
                    {
                        var emaPlot = PriceChart.Plot.Add.Scatter(emaTimes, ema21);
                        emaPlot.Axes.YAxis = PriceChart.Plot.Axes.Right;
                        emaPlot.Color = ScottPlot.Colors.Cyan;
                        emaPlot.LineWidth = 2;
                        emaPlot.MarkerSize = 0;
                        emaPlot.LegendText = "EMA(21)";
                    }
                }
            }
            
            // Draw any SuperNova annotations (signals/levels)
            AddSuperNovaAnnotationsToChart();

            PriceChart.Plot.Axes.DateTimeTicksBottom();
            PriceChart.Plot.Axes.AutoScale();
            PriceChart.Refresh();
        }
    }
    
    private void UpdateVolumeChart()
    {
        if (_priceData.Count > 0 && _volumeData.Count > 0)
        {
            // Clear existing volume plot
            VolumeChart.Plot.Clear();
            
            // Create volume bars with proper colors
            DateTime[] times = _priceData.Select(x => x.DateTime).ToArray();
            double[] volumes = _volumeData.ToArray();
            
            // Ensure we have matching data lengths
            int dataLength = Math.Min(times.Length, volumes.Length);
            if (dataLength > 0)
            {
                // Create volume bars as vertical rectangles
                for (int i = 0; i < dataLength; i++)
                {
                    // Determine bar color based on price movement (green for up, red for down)
                    var barColor = ScottPlot.Colors.Gray; // Default
                    
                    if (i > 0 && _priceData[i].Close > _priceData[i-1].Close)
                        barColor = ScottPlot.Colors.Green.WithAlpha(0.7); // Green for up days
                    else if (i > 0 && _priceData[i].Close < _priceData[i-1].Close)
                        barColor = ScottPlot.Colors.Red.WithAlpha(0.7);   // Red for down days
                    else
                        barColor = ScottPlot.Colors.Gray.WithAlpha(0.7);  // Gray for unchanged
                    
                    // Create volume bars using scatter points and vertical lines approach
                    // Convert DateTime to double for ScottPlot
                    double timeValue = times[i].ToOADate();
                    
                    // Add a scatter point at the top of the volume
                    var volumePoint = VolumeChart.Plot.Add.Scatter(new double[] { timeValue }, new double[] { volumes[i] });
                    volumePoint.Axes.YAxis = VolumeChart.Plot.Axes.Right;
                    volumePoint.Color = barColor;
                    volumePoint.LineWidth = 0;
                    volumePoint.MarkerSize = 2;
                    
                    // Add a vertical line from 0 to volume (using coordinate approach)
                    var volumeBaseLine = VolumeChart.Plot.Add.Scatter(new double[] { timeValue, timeValue }, new double[] { 0, volumes[i] });
                    volumeBaseLine.Axes.YAxis = VolumeChart.Plot.Axes.Right;
                    volumeBaseLine.Color = barColor;
                    volumeBaseLine.LineWidth = 3;
                    volumeBaseLine.MarkerSize = 0;
                }
                
                // Set time axis
                VolumeChart.Plot.Axes.DateTimeTicksBottom();
                
                // Auto-scale to fit data
                VolumeChart.Plot.Axes.AutoScale();
                
                VolumeChart.Refresh();
            }
        }
    }
    
    private void UpdateIndicatorCharts()
    {
        // Update RSI Chart (only if enabled)
        if (_indicatorStates["RSI"] && _priceData.Count > 14)
        {
            double[] closes = _priceData.Select(x => x.Close).ToArray();
            
            // Update RSI Chart
            RSIChart.Plot.Clear();
            
            // Keep reference lines
            var rsiLowLine = RSIChart.Plot.Add.HorizontalLine(30);
            rsiLowLine.Color = ScottPlot.Colors.Red.WithAlpha(0.5);
            var rsiHighLine = RSIChart.Plot.Add.HorizontalLine(70);
            rsiHighLine.Color = ScottPlot.Colors.Red.WithAlpha(0.5);
            var rsiMidLine = RSIChart.Plot.Add.HorizontalLine(50);
            rsiMidLine.Color = ScottPlot.Colors.Gray.WithAlpha(0.3);
            
            double[] rsiValues = CalculateRSI(closes, 14);
            if (rsiValues.Length > 0)
            {
                DateTime[] rsiTimes = _priceData.Skip(_priceData.Count - rsiValues.Length).Select(x => x.DateTime).ToArray();
                
                var rsiPlot = RSIChart.Plot.Add.Scatter(rsiTimes, rsiValues);
                rsiPlot.Axes.YAxis = RSIChart.Plot.Axes.Right;
                rsiPlot.Color = ScottPlot.Colors.Orange;
                rsiPlot.LineWidth = 2;
                rsiPlot.MarkerSize = 0;
            }
            
            RSIChart.Plot.Axes.DateTimeTicksBottom();
            RSIChart.Plot.Axes.SetLimitsY(0, 100);
            RSIChart.Plot.Axes.AutoScaleX();
        }
        else
        {
            // Clear RSI chart if disabled
            RSIChart.Plot.Clear();
        }
        RSIChart.Refresh();
        
        // Update MACD Chart (only if enabled)
        if (_indicatorStates["MACD"] && _priceData.Count > 26)
        {
            double[] closes = _priceData.Select(x => x.Close).ToArray();
            
            // Update MACD Chart
            MACDChart.Plot.Clear();
            
            // Keep zero line
            var macdZeroLine = MACDChart.Plot.Add.HorizontalLine(0);
            macdZeroLine.Color = ScottPlot.Colors.Gray.WithAlpha(0.5);
            
            var (macdLine, signalLine, histogram) = CalculateMACD(closes);
            
            if (macdLine.Length > 0)
            {
                DateTime[] macdTimes = _priceData.Skip(_priceData.Count - macdLine.Length).Select(x => x.DateTime).ToArray();
                
                // MACD Line
                var macdPlot = MACDChart.Plot.Add.Scatter(macdTimes, macdLine);
                macdPlot.Axes.YAxis = MACDChart.Plot.Axes.Right;
                macdPlot.Color = ScottPlot.Colors.Blue;
                macdPlot.LineWidth = 2;
                macdPlot.MarkerSize = 0;
                macdPlot.LegendText = "MACD";
                
                // Signal Line
                if (signalLine.Length > 0)
                {
                    DateTime[] signalTimes = _priceData.Skip(_priceData.Count - signalLine.Length).Select(x => x.DateTime).ToArray();
                    var signalPlot = MACDChart.Plot.Add.Scatter(signalTimes, signalLine);
                    signalPlot.Axes.YAxis = MACDChart.Plot.Axes.Right;
                    signalPlot.Color = ScottPlot.Colors.Red;
                    signalPlot.LineWidth = 1;
                    signalPlot.MarkerSize = 0;
                    signalPlot.LegendText = "Signal";
                }
                
                // Histogram (simplified as scatter with vertical lines)
                if (histogram.Length > 0)
                {
                    DateTime[] histTimes = _priceData.Skip(_priceData.Count - histogram.Length).Select(x => x.DateTime).ToArray();
                    
                    // Create histogram as vertical lines
                    var histogramPlot = MACDChart.Plot.Add.Scatter(histTimes, histogram);
                    histogramPlot.Axes.YAxis = MACDChart.Plot.Axes.Right;
                    histogramPlot.Color = ScottPlot.Colors.Green.WithAlpha(0.6);
                    histogramPlot.LineWidth = 0;
                    histogramPlot.MarkerSize = 3;
                    histogramPlot.LegendText = "Histogram";
                }
                
                // Enable legend
                MACDChart.Plot.Legend.IsVisible = true;
                MACDChart.Plot.Legend.BackgroundColor = ScottPlot.Color.FromHex("#161B22");
                MACDChart.Plot.Legend.FontColor = ScottPlot.Colors.White;
                MACDChart.Plot.Legend.OutlineColor = ScottPlot.Color.FromHex("#30363D");
                MACDChart.Plot.Legend.Alignment = ScottPlot.Alignment.UpperLeft;
            }
            
            MACDChart.Plot.Axes.DateTimeTicksBottom();
            MACDChart.Plot.Axes.AutoScale();
        }
        else
        {
            // Clear MACD chart if disabled
            MACDChart.Plot.Clear();
        }
        MACDChart.Refresh();
    }
    
    private double[] CalculateMovingAverage(double[] data, int period)
    {
        var result = new List<double>();
        for (int i = period - 1; i < data.Length; i++)
        {
            double sum = 0;
            for (int j = 0; j < period; j++)
            {
                sum += data[i - j];
            }
            result.Add(sum / period);
        }
        return result.ToArray();
    }
    
    private double[] CalculateRSI(double[] prices, int period = 14)
    {
        if (prices.Length < period + 1) return new double[0];
        
        var rsi = new List<double>();
        var gains = new List<double>();
        var losses = new List<double>();
        
        // Calculate initial gains and losses
        for (int i = 1; i < prices.Length; i++)
        {
            double change = prices[i] - prices[i - 1];
            gains.Add(Math.Max(change, 0));
            losses.Add(Math.Max(-change, 0));
        }
        
        // Calculate RSI
        for (int i = period - 1; i < gains.Count; i++)
        {
            double avgGain = gains.Skip(i - period + 1).Take(period).Average();
            double avgLoss = losses.Skip(i - period + 1).Take(period).Average();
            
            if (avgLoss == 0)
                rsi.Add(100);
            else
            {
                double rs = avgGain / avgLoss;
                rsi.Add(100 - (100 / (1 + rs)));
            }
        }
        
        return rsi.ToArray();
    }
    
    private (double[] macd, double[] signal, double[] histogram) CalculateMACD(double[] prices, int fastPeriod = 12, int slowPeriod = 26, int signalPeriod = 9)
    {
        if (prices.Length < slowPeriod) return (new double[0], new double[0], new double[0]);
        
        var fastEMA = CalculateEMA(prices, fastPeriod);
        var slowEMA = CalculateEMA(prices, slowPeriod);
        
        var macd = new List<double>();
        var startIndex = slowPeriod - 1;
        
        for (int i = 0; i < fastEMA.Length && i + startIndex < slowEMA.Length; i++)
        {
            macd.Add(fastEMA[i] - slowEMA[i + startIndex - (fastPeriod - 1)]);
        }
        
        var signal = CalculateEMA(macd.ToArray(), signalPeriod);
        var histogram = new List<double>();
        
        var signalStartIndex = signalPeriod - 1;
        for (int i = 0; i < signal.Length; i++)
        {
            histogram.Add(macd[i + signalStartIndex] - signal[i]);
        }
        
        return (macd.ToArray(), signal, histogram.ToArray());
    }
    
    private double[] CalculateEMA(double[] prices, int period)
    {
        if (prices.Length < period) return new double[0];
        
        var ema = new List<double>();
        double multiplier = 2.0 / (period + 1);
        double emaPrev = prices.Take(period).Average(); // Start with SMA
        ema.Add(emaPrev);
        
        for (int i = period; i < prices.Length; i++)
        {
            double emaToday = (prices[i] * multiplier) + (emaPrev * (1 - multiplier));
            ema.Add(emaToday);
            emaPrev = emaToday;
        }
        
        return ema.ToArray();
    }
    
    private (double[] upper, double[] middle, double[] lower) CalculateBollingerBands(double[] prices, int period = 20, double stdDev = 2.0)
    {
        if (prices.Length < period) return (new double[0], new double[0], new double[0]);
        
        var middle = CalculateMovingAverage(prices, period);
        var upper = new List<double>();
        var lower = new List<double>();
        
        for (int i = 0; i < middle.Length; i++)
        {
            var subset = prices.Skip(i).Take(period).ToArray();
            double mean = subset.Average();
            double variance = subset.Sum(x => Math.Pow(x - mean, 2)) / period;
            double standardDeviation = Math.Sqrt(variance);
            
            upper.Add(middle[i] + (stdDev * standardDeviation));
            lower.Add(middle[i] - (stdDev * standardDeviation));
        }
        
        return (upper.ToArray(), middle, lower.ToArray());
    }
    
    private void UpdateTimer_Tick(object? sender, EventArgs e)
    {
        try
        {
            // Simulate real-time price updates
            if (_priceData.Count > 0)
            {
                var lastPrice = _priceData.Last();
                double newPrice = lastPrice.Close + (_random.NextDouble() * 200 - 100);
                
                // Ensure price is positive
                newPrice = Math.Max(newPrice, 1000); // Minimum price of $1000
                
                // Update price data with new simulated price
                // OHLC constructor: (Open, High, Low, Close, DateTime, TimeSpan)
                double open = lastPrice.Close;
                double close = newPrice;
                double high = Math.Max(open, close);
                double low = Math.Min(open, close);
                
                var newCandle = new ScottPlot.OHLC(open, high, low, close, DateTime.Now, TimeSpan.FromMinutes(1));
                _priceData.Add(newCandle);
            
            // Keep only last 200 candles for performance
            if (_priceData.Count > 200)
            {
                _priceData.RemoveAt(0);
            }
            
            CurrentPrice = $"${newPrice:F2}";
            double change = ((newPrice - lastPrice.Close) / lastPrice.Close) * 100;
            PriceChange = $"{(change >= 0 ? "+" : "")}{change:F2}%";
            
            // Only update charts occasionally to show new price data
            if (_random.NextDouble() < 0.05) // 5% chance each tick - much less frequent
            {
                UpdateCharts();
                UpdateVolumeChart();
                UpdateIndicatorCharts();
            }
            
            // Update SuperNova annotation status (check targets/stops)
            if (_superNovaAnnotations.Count > 0)
            {
                UpdateAnnotationStatus();
            }
            
            // Update log (less frequently to avoid spam)
            if (_random.NextDouble() < 0.3) // 30% chance each tick
            {
                string logEntry = $"[{DateTime.Now:HH:mm:ss}] Price update: {CurrentPrice} ({PriceChange})\n";
                if (LogTextBlock != null)
                {
                    LogTextBlock.Text += logEntry;
                }
            }
            
            // Fetch AI prediction periodically
            if (_random.NextDouble() < 0.1) // 10% chance each tick
            {
                _ = FetchAIPredictionAsync();
            }
            
            // Auto-scroll log
            if (LogScrollViewer != null)
            {
                LogScrollViewer.ScrollToEnd();
            }
            }
        }
        catch (Exception ex)
        {
            // Handle any errors in timer tick to prevent crashes
            System.Diagnostics.Debug.WriteLine($"Timer tick error: {ex.Message}");
            
            // Log error without crashing
            try
            {
                Dispatcher.Invoke(() =>
                {
                    string errorEntry = $"[{DateTime.Now:HH:mm:ss}] ⚠️ Timer error: {ex.Message}\n";
                    LogTextBlock.Text += errorEntry;
                    LogScrollViewer.ScrollToEnd();
                });
            }
            catch
            {
                // If even logging fails, just ignore to prevent cascading crashes
            }
        }
    }
    
    private async Task InitializeSignalRConnection()
    {
        try
        {
            _hubConnection = new HubConnectionBuilder()
                .WithUrl("http://localhost:5000/tradingHub")
                .Build();
                
            _hubConnection.On<string>("MarketDataUpdate", (data) =>
            {
                // Handle market data updates from NautilusTrader
                Dispatcher.Invoke(() =>
                {
                    // Process and update UI
                });
            });
            
            _hubConnection.On<string>("AgentUpdate", (data) =>
            {
                // Handle agent status updates
                Dispatcher.Invoke(() =>
                {
                    // Update agent status display
                });
            });
            
            await _hubConnection.StartAsync();
            IsConnected = true;
        }
        catch (Exception ex)
        {
            // Handle connection error
            LogTextBlock.Text += $"[{DateTime.Now:HH:mm:ss}] Connection failed: {ex.Message}\n";
        }
    }
    
    private void MainWindow_Loaded(object sender, RoutedEventArgs e)
    {
        LogTextBlock.Text += $"[{DateTime.Now:HH:mm:ss}] NovaSignal Desktop loaded successfully\n";
    }
    
    private async void MainWindow_Closing(object? sender, CancelEventArgs e)
    {
        _updateTimer?.Stop();
        
        if (_hubConnection != null)
        {
            await _hubConnection.DisposeAsync();
        }
        
    }
    
    public event PropertyChangedEventHandler? PropertyChanged;
    
    private async Task FetchAIPredictionAsync()
    {
        try
        {
            var requestData = new
            {
                symbol = "BTC-USD",
                time_horizon = 24
            };
            
            var json = JsonConvert.SerializeObject(requestData);
            var content = new StringContent(json, System.Text.Encoding.UTF8, "application/json");
            
            var response = await _httpClient.PostAsync("http://localhost:8002/predict", content);
            if (response.IsSuccessStatusCode)
            {
                var responseJson = await response.Content.ReadAsStringAsync();
                var prediction = JsonConvert.DeserializeObject<dynamic>(responseJson);
                
                var predictedPrice = (double)(prediction?.predicted_price ?? 0);
                var confidence = (double)(prediction?.confidence ?? 0);
                var trend = (string)(prediction?.trend ?? "UNKNOWN");
                
                Dispatcher.Invoke(() =>
                {
                    AIPrediction = $"🔮 AI: ${predictedPrice:F0} ({confidence:P0}) {trend}";
                    
                    // Add to log
                    string logEntry = $"[{DateTime.Now:HH:mm:ss}] 🤖 AI Prediction: ${predictedPrice:F0} confidence {confidence:P0}\n";
                    LogTextBlock.Text += logEntry;
                    LogScrollViewer.ScrollToEnd();
                });
            }
        }
        catch (Exception)
        {
            Dispatcher.Invoke(() =>
            {
                AIPrediction = "🤖 AI: Connection Error";
            });
        }
    }
    
    private void NovaVault_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            // Add immediate log entry
            string logEntry = $"[{DateTime.Now:HH:mm:ss}] 🔒 Launching NovaVault...\n";
            LogTextBlock.Text += logEntry;
            LogScrollViewer.ScrollToEnd();
            
            // Launch integrated local NovaVault
            bool launched = false;
            
            // Strategy 1: Use integrated NovaVault with local virtual environment
            string localPythonPath = System.IO.Path.Combine(System.Environment.CurrentDirectory, "novavault", "novavault_env", "Scripts", "python.exe");
            string localScriptPath = System.IO.Path.Combine(System.Environment.CurrentDirectory, "novavault", "novavault.py");
            string localWorkingDir = System.IO.Path.Combine(System.Environment.CurrentDirectory, "novavault");
            
            if (System.IO.File.Exists(localPythonPath) && System.IO.File.Exists(localScriptPath))
            {
                try
                {
                    var process = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                    {
                        FileName = localPythonPath,
                        Arguments = $"\"{localScriptPath}\"",
                        UseShellExecute = true,
                        WorkingDirectory = localWorkingDir,
                        WindowStyle = System.Diagnostics.ProcessWindowStyle.Normal
                    });
                    launched = true;
                    logEntry = $"[{DateTime.Now:HH:mm:ss}] ✓ NovaVault launched (integrated) - PID: {process?.Id}\n";
                }
                catch (Exception ex)
                {
                    logEntry = $"[{DateTime.Now:HH:mm:ss}] ⚠️ Integrated NovaVault launch failed: {ex.Message}\n";
                    LogTextBlock.Text += logEntry;
                    LogScrollViewer.ScrollToEnd();
                }
            }
            
            // Strategy 2: Fallback to external NovaVault (legacy)
            if (!launched)
            {
                string externalScriptPath = @"C:\Users\Nova_\PROJECTS\API_Manager\API_Manager\novavault.py";
                if (System.IO.File.Exists(externalScriptPath))
                {
                    try
                    {
                        var process = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                        {
                            FileName = "python",
                            Arguments = $"\"{externalScriptPath}\"",
                            UseShellExecute = true,
                            WorkingDirectory = @"C:\Users\Nova_\PROJECTS\API_Manager\API_Manager",
                            WindowStyle = System.Diagnostics.ProcessWindowStyle.Normal
                        });
                        launched = true;
                        logEntry = $"[{DateTime.Now:HH:mm:ss}] ✓ NovaVault launched (external fallback) - PID: {process?.Id}\n";
                    }
                    catch (Exception ex)
                    {
                        logEntry = $"[{DateTime.Now:HH:mm:ss}] ⚠️ External NovaVault launch failed: {ex.Message}\n";
                        LogTextBlock.Text += logEntry;
                        LogScrollViewer.ScrollToEnd();
                    }
                }
            }
            
            if (!launched)
            {
                // Strategy 3: Use the existing batch file
                string batchPath = "launch_novavault.bat";
                if (System.IO.File.Exists(batchPath))
                {
                    var process = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                    {
                        FileName = batchPath,
                        UseShellExecute = true,
                        WorkingDirectory = System.Environment.CurrentDirectory
                    });
                    launched = true;
                    logEntry = $"[{DateTime.Now:HH:mm:ss}] ✓ NovaVault launched via batch file (PID: {process?.Id})\n";
                }
                else
                {
                    // Create temporary batch file as last resort
                    string tempBatchContent = @"@echo off
cd /d ""C:\Users\Nova_\PROJECTS\API_Manager\API_Manager""
echo Starting NovaVault...
python novavault.py
if errorlevel 1 (
    echo Failed to start NovaVault
    pause
)";
                    string tempBatchPath = System.IO.Path.Combine(System.IO.Path.GetTempPath(), "launch_novavault_temp.bat");
                    System.IO.File.WriteAllText(tempBatchPath, tempBatchContent);
                    
                    var process = System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                    {
                        FileName = tempBatchPath,
                        UseShellExecute = true
                    });
                    launched = true;
                    logEntry = $"[{DateTime.Now:HH:mm:ss}] ✓ NovaVault launched via temp batch file (PID: {process?.Id})\n";
                }
            }
            
            if (!launched)
            {
                MessageBox.Show("Could not launch NovaVault. Please check that Python is installed and NovaVault files exist.", "NovaVault Launch Failed", MessageBoxButton.OK, MessageBoxImage.Warning);
                logEntry = $"[{DateTime.Now:HH:mm:ss}] ⚠️ NovaVault launch failed - all strategies exhausted\n";
            }
            
            LogTextBlock.Text += logEntry;
            LogScrollViewer.ScrollToEnd();
        }
        catch (Exception ex)
        {
            MessageBox.Show($"Error launching NovaVault: {ex.Message}", "Launch Error", MessageBoxButton.OK, MessageBoxImage.Error);
            
            string logEntry = $"[{DateTime.Now:HH:mm:ss}] ❌ NovaVault launch error: {ex.Message}\n";
            LogTextBlock.Text += logEntry;
            LogScrollViewer.ScrollToEnd();
        }
    }
    
    protected virtual void OnPropertyChanged([System.Runtime.CompilerServices.CallerMemberName] string? propertyName = null)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }
    
    // Chart Zoom and Pan Event Handlers
    private void PriceChart_MouseWheel(object sender, System.Windows.Input.MouseWheelEventArgs e)
    {
        try
        {
            double zoomFactor = e.Delta > 0 ? 0.9 : 1.1; // Zoom in or out
            
            // Get current axis limits
            var xLimits = PriceChart.Plot.Axes.Bottom.Range;
            var yLimits = PriceChart.Plot.Axes.Right.Range;
            
            // Calculate new limits
            double xCenter = (xLimits.Min + xLimits.Max) / 2;
            double yCenter = (yLimits.Min + yLimits.Max) / 2;
            double xSpan = (xLimits.Max - xLimits.Min) * zoomFactor / 2;
            double ySpan = (yLimits.Max - yLimits.Min) * zoomFactor / 2;
            
            // Apply zoom
            PriceChart.Plot.Axes.SetLimits(xCenter - xSpan, xCenter + xSpan, yCenter - ySpan, yCenter + ySpan);
            PriceChart.Refresh();
            
            // Update other charts to match X-axis
            UpdateChartZoom(xCenter - xSpan, xCenter + xSpan);
        }
        catch (Exception ex)
        {
            // Handle zoom error gracefully
            System.Diagnostics.Debug.WriteLine($"Zoom error: {ex.Message}");
        }
    }
    
    private void ZoomInButton_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            var xLimits = PriceChart.Plot.Axes.Bottom.Range;
            var yLimits = PriceChart.Plot.Axes.Right.Range;
            
            double xCenter = (xLimits.Min + xLimits.Max) / 2;
            double yCenter = (yLimits.Min + yLimits.Max) / 2;
            double xSpan = (xLimits.Max - xLimits.Min) * 0.4; // Zoom in by 20%
            double ySpan = (yLimits.Max - yLimits.Min) * 0.4;
            
            PriceChart.Plot.Axes.SetLimits(xCenter - xSpan, xCenter + xSpan, yCenter - ySpan, yCenter + ySpan);
            PriceChart.Refresh();
            
            UpdateChartZoom(xCenter - xSpan, xCenter + xSpan);
        }
        catch { /* Handle gracefully */ }
    }
    
    private void ZoomOutButton_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            var xLimits = PriceChart.Plot.Axes.Bottom.Range;
            var yLimits = PriceChart.Plot.Axes.Right.Range;
            
            double xCenter = (xLimits.Min + xLimits.Max) / 2;
            double yCenter = (yLimits.Min + yLimits.Max) / 2;
            double xSpan = (xLimits.Max - xLimits.Min) * 0.6; // Zoom out by 20%
            double ySpan = (yLimits.Max - yLimits.Min) * 0.6;
            
            PriceChart.Plot.Axes.SetLimits(xCenter - xSpan, xCenter + xSpan, yCenter - ySpan, yCenter + ySpan);
            PriceChart.Refresh();
            
            UpdateChartZoom(xCenter - xSpan, xCenter + xSpan);
        }
        catch { /* Handle gracefully */ }
    }
    
    private void FitToDataButton_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            PriceChart.Plot.Axes.AutoScale();
            VolumeChart.Plot.Axes.AutoScale();
            RSIChart.Plot.Axes.AutoScale();
            MACDChart.Plot.Axes.AutoScale();
            
            PriceChart.Refresh();
            VolumeChart.Refresh();
            RSIChart.Refresh();
            MACDChart.Refresh();
        }
        catch { /* Handle gracefully */ }
    }
    
    private void ResetZoomButton_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            // Reset to show all data
            PriceChart.Plot.Axes.AutoScale();
            PriceChart.Refresh();
            
            // Update other charts
            var xLimits = PriceChart.Plot.Axes.Bottom.Range;
            UpdateChartZoom(xLimits.Min, xLimits.Max);
        }
        catch { /* Handle gracefully */ }
    }
    
    private void UpdateChartZoom(double xMin, double xMax)
    {
        try
        {
            // Synchronize X-axis across all charts
            VolumeChart.Plot.Axes.SetLimitsX(xMin, xMax);
            RSIChart.Plot.Axes.SetLimitsX(xMin, xMax);
            MACDChart.Plot.Axes.SetLimitsX(xMin, xMax);
            
            // Refresh other charts
            VolumeChart.Refresh();
            RSIChart.Refresh();
            MACDChart.Refresh();
        }
        catch { /* Handle gracefully */ }
    }
    
    private void TimeFrame_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            if (sender is Button button && button.Tag is string timeframe)
            {
                // Update visual selection
                UpdateTimeframeButtonSelection(button);
                
                // Update current timeframe
                _currentTimeframe = timeframe;
                
                // Generate new data for the selected timeframe
                GenerateTimeframeData(timeframe);
                
                // Update all charts
                UpdateCharts();
                UpdateVolumeChart();
                UpdateIndicatorCharts();
                
                // Add log entry
                string logEntry = $"[{DateTime.Now:HH:mm:ss}] 📊 Switched to {timeframe} timeframe\n";
                LogTextBlock.Text += logEntry;
                LogScrollViewer.ScrollToEnd();
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Timeframe switch error: {ex.Message}");
        }
    }
    
    private void UpdateTimeframeButtonSelection(Button selectedButton)
    {
        try
        {
            // Reset all timeframe buttons to default style
            var timeframeButtons = new[] { TimeFrame1m, TimeFrame5m, TimeFrame15m, TimeFrame1h, TimeFrame4h, TimeFrame1d, TimeFrame1w };
            
            foreach (var btn in timeframeButtons)
            {
                if (btn != null)
                {
                    btn.Background = new System.Windows.Media.SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#30363D"));
                }
            }
            
            // Highlight selected button
            selectedButton.Background = new System.Windows.Media.SolidColorBrush((System.Windows.Media.Color)System.Windows.Media.ColorConverter.ConvertFromString("#238BDF"));
            _selectedTimeframeButton = selectedButton;
        }
        catch { /* Handle gracefully */ }
    }
    
    private void GenerateTimeframeData(string timeframe)
    {
        try
        {
            // Clear existing data
            _priceData.Clear();
            _volumeData.Clear();
            _rsiData.Clear();
            
            // Determine data points and time interval based on timeframe
            int dataPoints;
            TimeSpan interval;
            DateTime startTime;
            
            switch (timeframe)
            {
                case "1m":
                    dataPoints = 200;
                    interval = TimeSpan.FromMinutes(1);
                    startTime = DateTime.Now.AddMinutes(-dataPoints);
                    break;
                case "5m":
                    dataPoints = 150;
                    interval = TimeSpan.FromMinutes(5);
                    startTime = DateTime.Now.AddMinutes(-dataPoints * 5);
                    break;
                case "15m":
                    dataPoints = 100;
                    interval = TimeSpan.FromMinutes(15);
                    startTime = DateTime.Now.AddMinutes(-dataPoints * 15);
                    break;
                case "1h":
                    dataPoints = 100;
                    interval = TimeSpan.FromHours(1);
                    startTime = DateTime.Now.AddHours(-dataPoints);
                    break;
                case "4h":
                    dataPoints = 80;
                    interval = TimeSpan.FromHours(4);
                    startTime = DateTime.Now.AddHours(-dataPoints * 4);
                    break;
                case "1d":
                    dataPoints = 60;
                    interval = TimeSpan.FromDays(1);
                    startTime = DateTime.Now.AddDays(-dataPoints);
                    break;
                case "1w":
                    dataPoints = 52;
                    interval = TimeSpan.FromDays(7);
                    startTime = DateTime.Now.AddDays(-dataPoints * 7);
                    break;
                default:
                    dataPoints = 100;
                    interval = TimeSpan.FromMinutes(15);
                    startTime = DateTime.Now.AddMinutes(-dataPoints * 15);
                    break;
            }
            
            // Generate sample data with appropriate volatility for timeframe
            double basePrice = 45000.0;
            double volatilityMultiplier = timeframe switch
            {
                "1m" => 0.5,
                "5m" => 1.0,
                "15m" => 1.5,
                "1h" => 2.0,
                "4h" => 3.0,
                "1d" => 4.0,
                "1w" => 6.0,
                _ => 1.5
            };
            
            for (int i = 0; i < dataPoints; i++)
            {
                double volatility = _random.NextDouble() * 1000 * volatilityMultiplier - 500 * volatilityMultiplier;
                double open = basePrice + volatility;
                double close = open + (_random.NextDouble() * 400 * volatilityMultiplier - 200 * volatilityMultiplier);
                double high = Math.Max(open, close) + (_random.NextDouble() * 200 * volatilityMultiplier);
                double low = Math.Min(open, close) - (_random.NextDouble() * 200 * volatilityMultiplier);
                
                _priceData.Add(new OHLC(open, high, low, close, startTime.Add(TimeSpan.FromTicks(interval.Ticks * i)), interval));
                _volumeData.Add(_random.NextDouble() * 1000000 * (timeframe == "1m" ? 0.5 : timeframe == "1w" ? 3.0 : 1.0));
                _rsiData.Add(_random.NextDouble() * 100);
                
                basePrice = close;
            }
            
            // Calculate Heikin-Ashi data
            CalculateHeikinAshi();
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Data generation error: {ex.Message}");
        }
    }
    
    private void CalculateHeikinAshi()
    {
        try
        {
            _heikinAshiData.Clear();
            
            if (_priceData.Count == 0) return;
            
            // First Heikin-Ashi candle
            var firstCandle = _priceData[0];
            double haOpen = (firstCandle.Open + firstCandle.Close) / 2;
            double haClose = (firstCandle.Open + firstCandle.High + firstCandle.Low + firstCandle.Close) / 4;
            double haHigh = Math.Max(Math.Max(firstCandle.High, haOpen), haClose);
            double haLow = Math.Min(Math.Min(firstCandle.Low, haOpen), haClose);
            
            _heikinAshiData.Add(new OHLC(haOpen, haHigh, haLow, haClose, firstCandle.DateTime, firstCandle.TimeSpan));
            
            // Calculate subsequent Heikin-Ashi candles
            for (int i = 1; i < _priceData.Count; i++)
            {
                var currentCandle = _priceData[i];
                var prevHA = _heikinAshiData[i - 1];
                
                haClose = (currentCandle.Open + currentCandle.High + currentCandle.Low + currentCandle.Close) / 4;
                haOpen = (prevHA.Open + prevHA.Close) / 2;
                haHigh = Math.Max(Math.Max(currentCandle.High, haOpen), haClose);
                haLow = Math.Min(Math.Min(currentCandle.Low, haOpen), haClose);
                
                _heikinAshiData.Add(new OHLC(haOpen, haHigh, haLow, haClose, currentCandle.DateTime, currentCandle.TimeSpan));
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Heikin-Ashi calculation error: {ex.Message}");
        }
    }
    
    private void ChartType_Changed(object sender, RoutedEventArgs e)
    {
        try
        {
            if (sender is RadioButton radioButton)
            {
                string chartType = radioButton.Name switch
                {
                    "CandlestickRadio" => "Candlestick",
                    "HeikinAshiRadio" => "Heikin-Ashi",
                    "LineChartRadio" => "Line",
                    "OHLCRadio" => "OHLC",
                    _ => "Candlestick"
                };
                
                _currentChartType = chartType;
                
                // Recalculate Heikin-Ashi if needed
                if (chartType == "Heikin-Ashi")
                {
                    CalculateHeikinAshi();
                }
                
                // Update charts
                UpdateCharts();
                
                // Log chart type change
                string logEntry = $"[{DateTime.Now:HH:mm:ss}] 📊 Chart type changed to {chartType}\n";
                LogTextBlock.Text += logEntry;
                LogScrollViewer.ScrollToEnd();
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Chart type change error: {ex.Message}");
        }
    }
    
    private void Indicator_Toggled(object sender, RoutedEventArgs e)
    {
        try
        {
            if (sender is CheckBox checkBox)
            {
                string indicatorName = checkBox.Name switch
                {
                    "SMA20Check" => "SMA20",
                    "SMA50Check" => "SMA50",
                    "EMA21Check" => "EMA21",
                    "BollingerBandsCheck" => "BollingerBands",
                    "VWAPCheck" => "VWAP",
                    "ParabolicSARCheck" => "ParabolicSAR",
                    "RSICheck" => "RSI",
                    "MACDCheck" => "MACD",
                    "StochasticCheck" => "Stochastic",
                    "WilliamsRCheck" => "WilliamsR",
                    "CCICheck" => "CCI",
                    "MomentumCheck" => "Momentum",
                    "ATRCheck" => "ATR",
                    "OBVCheck" => "OBV",
                    "ROCCheck" => "ROC",
                    _ => ""
                };
                
                if (!string.IsNullOrEmpty(indicatorName))
                {
                    _indicatorStates[indicatorName] = checkBox.IsChecked == true;
                    
                    // Update charts
                    UpdateCharts();
                    UpdateIndicatorCharts();
                    
                    // Log indicator toggle
                    string action = checkBox.IsChecked == true ? "enabled" : "disabled";
                    string logEntry = $"[{DateTime.Now:HH:mm:ss}] 📊 {indicatorName} {action}\n";
                    LogTextBlock.Text += logEntry;
                    LogScrollViewer.ScrollToEnd();
                }
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Indicator toggle error: {ex.Message}");
        }
    }
    
    private void ToggleIndicatorsPanel_Click(object sender, RoutedEventArgs e)
    {
        // Placeholder for expanding/collapsing advanced settings
        // Could show additional indicator configuration options
    }
    
    #region SuperNova Integration
    
    /// <summary>
    /// Initialize SuperNova Chat
    /// </summary>
    private void InitializeSuperNovaChat()
    {
        try
        {
            // Initialize with welcome message
            SuperNovaChatControl.Loaded += (s, e) =>
            {
                // Add welcome message
                var welcomeMethod = SuperNovaChatControl.GetType().GetMethod("AddWelcomeMessage", 
                    System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
                welcomeMethod?.Invoke(SuperNovaChatControl, null);
            };
        }
        catch (Exception ex)
        {
            string errorEntry = $"[{DateTime.Now:HH:mm:ss}] ⚠️ SuperNova Chat initialization warning: {ex.Message}\n";
            LogTextBlock.Text += errorEntry;
            LogScrollViewer.ScrollToEnd();
        }
    }
    
    
    /// <summary>
    /// Handle recommendations received from SuperNova Chat
    /// </summary>
    private void SuperNovaChat_RecommendationReceived(object sender, SuperNovaRecommendationEventArgs e)
    {
        try
        {
            var recommendation = e.Recommendation;
            
            // Log the recommendation
            string logEntry = $"[{DateTime.Now:HH:mm:ss}] 🌟 SuperNova Recommendation: {recommendation.Action} {recommendation.Symbol}\n";
            logEntry += $"                   Entry: ${recommendation.EntryPrice:F2} | Target: ${recommendation.TargetPrice:F2} | Stop: ${recommendation.StopLoss:F2}\n";
            logEntry += $"                   Confidence: {recommendation.Confidence:P0} | Success Probability: {recommendation.ProbabilityOfSuccess:P0}\n";
            LogTextBlock.Text += logEntry;
            LogScrollViewer.ScrollToEnd();
            
            // Add chart annotation
            AddSuperNovaAnnotationToChart(recommendation);
            
            // Update charts to show the new annotation
            UpdateCharts();
        }
        catch (Exception ex)
        {
            string errorEntry = $"[{DateTime.Now:HH:mm:ss}] ⚠️ Error processing SuperNova recommendation: {ex.Message}\n";
            LogTextBlock.Text += errorEntry;
            LogScrollViewer.ScrollToEnd();
        }
    }
    
    /// <summary>
    /// Add SuperNova annotations to the price chart
    /// </summary>
    private void AddSuperNovaAnnotationsToChart()
    {
        try
        {
            if (_superNovaAnnotations.Count == 0) return;
            
            var buyAnnotations = new List<DateTime>();
            var buyPrices = new List<double>();
            var sellAnnotations = new List<DateTime>();
            var sellPrices = new List<double>();
            
            // Get chart current view range for annotation placement
            var xAxis = PriceChart.Plot.Axes.Bottom.Range;
            double xSpan = xAxis.Max - xAxis.Min;
            double xOffset = xSpan * 0.02; // 2% offset for horizontal lines
            
            foreach (var annotation in _superNovaAnnotations)
            {
                var rec = annotation.Recommendation;
                
                // Use entry price if available, otherwise use current chart data
                double price = rec.EntryPrice > 0 ? rec.EntryPrice : GetCurrentPriceForTime(annotation.Timestamp);
                
                // Place signal annotation on the chart
                if (rec.Action.ToUpper() == "BUY" || rec.Action.ToUpper() == "LONG")
                {
                    buyAnnotations.Add(annotation.Timestamp);
                    buyPrices.Add(price * 0.995); // Slightly below for visibility
                    
                    // Add horizontal price levels (entry, target, stop) for BUY signals
                    AddPriceLevelsToChart(annotation, true, xOffset);
                }
                else if (rec.Action.ToUpper() == "SELL" || rec.Action.ToUpper() == "SHORT")
                {
                    sellAnnotations.Add(annotation.Timestamp);
                    sellPrices.Add(price * 1.005); // Slightly above for visibility
                    
                    // Add horizontal price levels (entry, target, stop) for SELL signals
                    AddPriceLevelsToChart(annotation, false, xOffset);
                }
            }
            
            // Add enhanced SuperNova BUY signals
            if (buyAnnotations.Count > 0)
            {
                // Main buy signal markers
                var supernovaBuySignals = PriceChart.Plot.Add.Scatter(buyAnnotations.ToArray(), buyPrices.ToArray());
                supernovaBuySignals.Axes.YAxis = PriceChart.Plot.Axes.Right;
                supernovaBuySignals.Color = ScottPlot.Color.FromHex("#00FF88"); // SuperNova green
                supernovaBuySignals.MarkerSize = 20; // Larger for visibility
                supernovaBuySignals.LineWidth = 0;
                supernovaBuySignals.MarkerShape = ScottPlot.MarkerShape.FilledTriangleUp;
                supernovaBuySignals.LegendText = "🌟 SuperNova BUY";
                
                // Add glow effect for buy signals
                var buyGlow = PriceChart.Plot.Add.Scatter(buyAnnotations.ToArray(), buyPrices.ToArray());
                buyGlow.Axes.YAxis = PriceChart.Plot.Axes.Right;
                buyGlow.Color = ScottPlot.Color.FromHex("#00FF88").WithAlpha(0.3);
                buyGlow.MarkerSize = 35; // Larger glow
                buyGlow.LineWidth = 0;
                buyGlow.MarkerShape = ScottPlot.MarkerShape.FilledCircle;
                
                // Add text labels for buy signals
                for (int i = 0; i < buyAnnotations.Count; i++)
                {
                    var buyLabel = PriceChart.Plot.Add.Text("🚀 BUY", buyAnnotations[i].ToOADate(), buyPrices[i] * 1.02);
                    buyLabel.LabelFontSize = 12;
                    buyLabel.LabelFontColor = ScottPlot.Color.FromHex("#00FF88");
                    buyLabel.LabelBackgroundColor = ScottPlot.Color.FromHex("#000000").WithAlpha(0.8);
                    buyLabel.LabelBorderColor = ScottPlot.Color.FromHex("#00FF88");
                    buyLabel.LabelBorderWidth = 2;
                }
            }
            
            // Add enhanced SuperNova SELL signals
            if (sellAnnotations.Count > 0)
            {
                // Main sell signal markers
                var supernovaSellSignals = PriceChart.Plot.Add.Scatter(sellAnnotations.ToArray(), sellPrices.ToArray());
                supernovaSellSignals.Axes.YAxis = PriceChart.Plot.Axes.Right;
                supernovaSellSignals.Color = ScottPlot.Color.FromHex("#FF6B6B"); // SuperNova red
                supernovaSellSignals.MarkerSize = 20; // Larger for visibility
                supernovaSellSignals.LineWidth = 0;
                supernovaSellSignals.MarkerShape = ScottPlot.MarkerShape.FilledTriangleDown;
                supernovaSellSignals.LegendText = "🌟 SuperNova SELL";
                
                // Add glow effect for sell signals
                var sellGlow = PriceChart.Plot.Add.Scatter(sellAnnotations.ToArray(), sellPrices.ToArray());
                sellGlow.Axes.YAxis = PriceChart.Plot.Axes.Right;
                sellGlow.Color = ScottPlot.Color.FromHex("#FF6B6B").WithAlpha(0.3);
                sellGlow.MarkerSize = 35; // Larger glow
                sellGlow.LineWidth = 0;
                sellGlow.MarkerShape = ScottPlot.MarkerShape.FilledCircle;
                
                // Add text labels for sell signals
                for (int i = 0; i < sellAnnotations.Count; i++)
                {
                    var sellLabel = PriceChart.Plot.Add.Text("📉 SELL", sellAnnotations[i].ToOADate(), sellPrices[i] * 0.98);
                    sellLabel.LabelFontSize = 12;
                    sellLabel.LabelFontColor = ScottPlot.Color.FromHex("#FF6B6B");
                    sellLabel.LabelBackgroundColor = ScottPlot.Color.FromHex("#000000").WithAlpha(0.8);
                    sellLabel.LabelBorderColor = ScottPlot.Color.FromHex("#FF6B6B");
                    sellLabel.LabelBorderWidth = 2;
                }
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Error adding SuperNova annotations: {ex.Message}");
        }
    }
    
    /// <summary>
    /// Get current price for a given timestamp (approximation based on chart data)
    /// </summary>
    private double GetCurrentPriceForTime(DateTime timestamp)
    {
        try
        {
            if (_priceData.Count == 0) return 45000.0; // Default
            
            // Find the closest price data point
            var closestData = _priceData
                .OrderBy(p => Math.Abs((p.DateTime - timestamp).TotalMinutes))
                .FirstOrDefault();
            
            // OHLC is a struct, so FirstOrDefault() will return default(OHLC) if not found
            // We can check if it's default by checking if DateTime is default
            if (closestData.DateTime != default(DateTime))
                return closestData.Close;
            
            return _priceData.Count > 0 ? _priceData.Last().Close : 45000.0;
        }
        catch
        {
            if (_priceData.Count > 0)
            {
                return _priceData.Last().Close;
            }
            return 45000.0;
        }
    }
    
    /// <summary>
    /// Add horizontal price levels (entry, target, stop-loss) to chart for SuperNova recommendations
    /// </summary>
    private void AddPriceLevelsToChart(SuperNovaChartAnnotation annotation, bool isBuySignal, double xOffset)
    {
        try
        {
            var rec = annotation.Recommendation;
            
            // Get current chart time range
            var xAxisRange = PriceChart.Plot.Axes.Bottom.Range;
            double startTime = xAxisRange.Min;
            double endTime = startTime + (xAxisRange.Max - startTime) * 0.6; // Show lines for 60% of visible range
            
            // Convert timestamp to numeric value for horizontal lines
            double timeStamp = annotation.Timestamp.ToOADate();
            
            // Entry Price Level
            if (rec.EntryPrice > 0)
            {
                var entryLine = PriceChart.Plot.Add.HorizontalLine(rec.EntryPrice);
                entryLine.Color = ScottPlot.Color.FromHex(isBuySignal ? "#00FF88" : "#FF6B6B").WithAlpha(0.8);
                entryLine.LineWidth = 2;
                entryLine.LinePattern = ScottPlot.LinePattern.Solid;
                entryLine.Axes.YAxis = PriceChart.Plot.Axes.Right;
                
                // Add text annotation for entry price
                var entryText = PriceChart.Plot.Add.Text($"Entry: ${rec.EntryPrice:F2}", timeStamp, rec.EntryPrice);
                entryText.LabelFontColor = ScottPlot.Color.FromHex("#FFFFFF");
                entryText.LabelBackgroundColor = ScottPlot.Color.FromHex(isBuySignal ? "#00FF88" : "#FF6B6B").WithAlpha(0.8);
                entryText.LabelBorderColor = ScottPlot.Color.FromHex("#333333");
                entryText.LabelFontSize = 10;
                entryText.Axes.YAxis = PriceChart.Plot.Axes.Right;
            }
            
            // Target Price Level
            if (rec.TargetPrice > 0)
            {
                var targetLine = PriceChart.Plot.Add.HorizontalLine(rec.TargetPrice);
                targetLine.Color = ScottPlot.Color.FromHex("#FFD700").WithAlpha(0.7); // Gold for targets
                targetLine.LineWidth = 2;
                targetLine.LinePattern = ScottPlot.LinePattern.Dashed;
                targetLine.Axes.YAxis = PriceChart.Plot.Axes.Right;
                
                // Add text annotation for target price
                var targetText = PriceChart.Plot.Add.Text($"Target: ${rec.TargetPrice:F2}", timeStamp + xOffset * 0.5, rec.TargetPrice);
                targetText.LabelFontColor = ScottPlot.Color.FromHex("#000000");
                targetText.LabelBackgroundColor = ScottPlot.Color.FromHex("#FFD700").WithAlpha(0.8);
                targetText.LabelBorderColor = ScottPlot.Color.FromHex("#B8860B");
                targetText.LabelFontSize = 10;
                targetText.Axes.YAxis = PriceChart.Plot.Axes.Right;
            }
            
            // Stop-Loss Price Level
            if (rec.StopLoss > 0)
            {
                var stopLine = PriceChart.Plot.Add.HorizontalLine(rec.StopLoss);
                stopLine.Color = ScottPlot.Color.FromHex("#DC143C").WithAlpha(0.7); // Crimson for stop-loss
                stopLine.LineWidth = 2;
                stopLine.LinePattern = ScottPlot.LinePattern.Dotted;
                stopLine.Axes.YAxis = PriceChart.Plot.Axes.Right;
                
                // Add text annotation for stop-loss
                var stopText = PriceChart.Plot.Add.Text($"Stop: ${rec.StopLoss:F2}", timeStamp + xOffset, rec.StopLoss);
                stopText.LabelFontColor = ScottPlot.Color.FromHex("#FFFFFF");
                stopText.LabelBackgroundColor = ScottPlot.Color.FromHex("#DC143C").WithAlpha(0.8);
                stopText.LabelBorderColor = ScottPlot.Color.FromHex("#8B0000");
                stopText.LabelFontSize = 10;
                stopText.Axes.YAxis = PriceChart.Plot.Axes.Right;
            }
            
            // Add trade info box
            if (rec.Confidence > 0)
            {
                string tradeInfo = $"{rec.Symbol} {rec.Action.ToUpper()}\nConfidence: {rec.Confidence:P0}\nR/R: {CalculateRiskRewardRatio(rec):F2}";
                var infoText = PriceChart.Plot.Add.Text(tradeInfo, timeStamp + xOffset * 1.5, rec.EntryPrice > 0 ? rec.EntryPrice * 1.01 : GetCurrentPriceForTime(annotation.Timestamp) * 1.01);
                infoText.LabelFontColor = ScottPlot.Color.FromHex("#FFFFFF");
                infoText.LabelBackgroundColor = ScottPlot.Color.FromHex("#333333").WithAlpha(0.9);
                infoText.LabelBorderColor = ScottPlot.Color.FromHex(isBuySignal ? "#00FF88" : "#FF6B6B");
                infoText.LabelFontSize = 9;
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Error adding price levels to chart: {ex.Message}");
        }
    }
    
    /// <summary>
    /// Calculate Risk/Reward ratio for a recommendation
    /// </summary>
    private double CalculateRiskRewardRatio(SuperNovaRecommendation rec)
    {
        try
        {
            if (rec.EntryPrice <= 0 || rec.TargetPrice <= 0 || rec.StopLoss <= 0)
                return 0.0;
            
            bool isLong = rec.Action.ToUpper() == "BUY" || rec.Action.ToUpper() == "LONG";
            
            if (isLong)
            {
                double reward = rec.TargetPrice - rec.EntryPrice;
                double risk = rec.EntryPrice - rec.StopLoss;
                return risk > 0 ? reward / risk : 0.0;
            }
            else
            {
                double reward = rec.EntryPrice - rec.TargetPrice;
                double risk = rec.StopLoss - rec.EntryPrice;
                return risk > 0 ? reward / risk : 0.0;
            }
        }
        catch
        {
            return 0.0;
        }
    }
    
    /// <summary>
    /// Add SuperNova recommendation annotation to price chart
    /// </summary>
    private void AddSuperNovaAnnotationToChart(SuperNovaRecommendation recommendation)
    {
        try
        {
            if (recommendation.Action == "ERROR" || recommendation.Action == "HOLD") return;
            
            var annotation = new SuperNovaChartAnnotation
            {
                Recommendation = recommendation,
                Timestamp = DateTime.Now
            };
            
            _superNovaAnnotations.Add(annotation);
            
            // Keep only last 5 annotations to avoid clutter
            if (_superNovaAnnotations.Count > 5)
            {
                _superNovaAnnotations.RemoveRange(0, _superNovaAnnotations.Count - 5);
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Error adding SuperNova annotation: {ex.Message}");
        }
    }
    
    /// <summary>
    /// Clear all SuperNova annotations from the chart
    /// </summary>
    private void ClearSuperNovaAnnotations()
    {
        try
        {
            _superNovaAnnotations.Clear();
            
            // Force chart update to remove annotations
            UpdateCharts();
            
            string logEntry = $"[{DateTime.Now:HH:mm:ss}] 🧹 SuperNova chart annotations cleared\n";
            LogTextBlock.Text += logEntry;
            LogScrollViewer.ScrollToEnd();
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Error clearing SuperNova annotations: {ex.Message}");
        }
    }
    
    /// <summary>
    /// Remove oldest SuperNova annotation to prevent chart clutter
    /// </summary>
    private void RemoveOldestAnnotation()
    {
        try
        {
            if (_superNovaAnnotations.Count > 0)
            {
                _superNovaAnnotations.RemoveAt(0);
                UpdateCharts(); // Refresh chart
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Error removing oldest annotation: {ex.Message}");
        }
    }
    
    /// <summary>
    /// Get active SuperNova trades (recent annotations)
    /// </summary>
    private List<SuperNovaChartAnnotation> GetActiveAnnotations(int maxAge = 60)
    {
        try
        {
            var cutoffTime = DateTime.Now.AddMinutes(-maxAge);
            return _superNovaAnnotations
                .Where(a => a.Timestamp > cutoffTime)
                .ToList();
        }
        catch
        {
            return new List<SuperNovaChartAnnotation>();
        }
    }
    
    /// <summary>
    /// Update annotation status based on current price vs targets/stops
    /// </summary>
    private void UpdateAnnotationStatus()
    {
        try
        {
            if (_priceData.Count == 0) return;
            
            double currentPrice = _priceData.Last().Close;
            var activeAnnotations = GetActiveAnnotations(120); // 2 hours
            
            foreach (var annotation in activeAnnotations)
            {
                var rec = annotation.Recommendation;
                bool isLong = rec.Action.ToUpper() == "BUY" || rec.Action.ToUpper() == "LONG";
                
                // Check if target hit
                if (rec.TargetPrice > 0)
                {
                    bool targetHit = isLong ? currentPrice >= rec.TargetPrice : currentPrice <= rec.TargetPrice;
                    if (targetHit)
                    {
                        string logEntry = $"[{DateTime.Now:HH:mm:ss}] 🎯 SuperNova TARGET HIT: {rec.Symbol} {rec.Action} at ${currentPrice:F2}\n";
                        LogTextBlock.Text += logEntry;
                        LogScrollViewer.ScrollToEnd();
                    }
                }
                
                // Check if stop-loss hit
                if (rec.StopLoss > 0)
                {
                    bool stopHit = isLong ? currentPrice <= rec.StopLoss : currentPrice >= rec.StopLoss;
                    if (stopHit)
                    {
                        string logEntry = $"[{DateTime.Now:HH:mm:ss}] 🛑 SuperNova STOP-LOSS HIT: {rec.Symbol} {rec.Action} at ${currentPrice:F2}\n";
                        LogTextBlock.Text += logEntry;
                        LogScrollViewer.ScrollToEnd();
                    }
                }
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Error updating annotation status: {ex.Message}");
        }
    }
    
    /// <summary>
    /// Context menu event handler to clear SuperNova annotations
    /// </summary>
    private void ClearSuperNovaAnnotations_Click(object sender, RoutedEventArgs e)
    {
        ClearSuperNovaAnnotations();
    }
    
    /// <summary>
    /// Context menu event handler to refresh chart
    /// </summary>
    private void RefreshChart_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            UpdateCharts();
            UpdateVolumeChart();
            UpdateIndicatorCharts();
            
            string logEntry = $"[{DateTime.Now:HH:mm:ss}] 🔄 Charts refreshed manually\n";
            LogTextBlock.Text += logEntry;
            LogScrollViewer.ScrollToEnd();
        }
        catch (Exception ex)
        {
            string errorEntry = $"[{DateTime.Now:HH:mm:ss}] ❌ Chart refresh error: {ex.Message}\n";
            LogTextBlock.Text += errorEntry;
            LogScrollViewer.ScrollToEnd();
        }
    }
    
    /// <summary>
    /// Context menu event handler to export chart
    /// </summary>
    private void ExportChart_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            var saveDialog = new Microsoft.Win32.SaveFileDialog
            {
                Filter = "PNG Image (*.png)|*.png|JPEG Image (*.jpg)|*.jpg|All Files (*.*)|*.*",
                DefaultExt = "png",
                FileName = $"NovaSignal_Chart_{DateTime.Now:yyyyMMdd_HHmmss}"
            };
            
            if (saveDialog.ShowDialog() == true)
            {
                PriceChart.Plot.Save(saveDialog.FileName, 1920, 1080);
                
                string logEntry = $"[{DateTime.Now:HH:mm:ss}] 💾 Chart exported to: {System.IO.Path.GetFileName(saveDialog.FileName)}\n";
                LogTextBlock.Text += logEntry;
                LogScrollViewer.ScrollToEnd();
            }
        }
        catch (Exception ex)
        {
            string errorEntry = $"[{DateTime.Now:HH:mm:ss}] ❌ Chart export error: {ex.Message}\n";
            LogTextBlock.Text += errorEntry;
            LogScrollViewer.ScrollToEnd();
        }
    }
    
    /// <summary>
    /// Context menu event handler for chart settings
    /// </summary>
    private void ChartSettings_Click(object sender, RoutedEventArgs e)
    {
        try
        {
            // Show chart configuration options
            string settingsInfo = $"Current Chart Settings:\n\n" +
                                $"Chart Type: {_currentChartType}\n" +
                                $"SuperNova Annotations: {_superNovaAnnotations.Count} active\n" +
                                $"Price Data Points: {_priceData.Count}\n" +
                                $"Active Indicators: {_indicatorStates.Count(kvp => kvp.Value)}\n\n" +
                                $"Use the indicators panel on the right to adjust settings.";
            
            MessageBox.Show(settingsInfo, "Chart Settings", MessageBoxButton.OK, MessageBoxImage.Information);
        }
        catch (Exception ex)
        {
            string errorEntry = $"[{DateTime.Now:HH:mm:ss}] ❌ Chart settings error: {ex.Message}\n";
            LogTextBlock.Text += errorEntry;
            LogScrollViewer.ScrollToEnd();
        }
    }
    
    /// <summary>
    /// Handle symbol selection changes from the ComboBox
    /// </summary>
    private void SymbolComboBox_SelectionChanged(object sender, SelectionChangedEventArgs e)
    {
        try
        {
            if (sender is ComboBox comboBox && comboBox.SelectedItem is ComboBoxItem selectedItem)
            {
                string selectedSymbol = selectedItem.Content.ToString() ?? "BTC-USD";
                
                // Update chart title and data source
                OnSymbolChanged(selectedSymbol);
                
                // Log the symbol change (only if UI elements are initialized)
                if (LogTextBlock != null && LogScrollViewer != null)
                {
                    string logEntry = $"[{DateTime.Now:HH:mm:ss}] 📊 Symbol changed to: {selectedSymbol}\n";
                    LogTextBlock.Text += logEntry;
                    LogScrollViewer.ScrollToEnd();
                }
            }
        }
        catch (Exception ex)
        {
            // Only log if UI elements are available
            if (LogTextBlock != null && LogScrollViewer != null)
            {
                string errorEntry = $"[{DateTime.Now:HH:mm:ss}] ⚠️ Error changing symbol: {ex.Message}\n";
                LogTextBlock.Text += errorEntry;
                LogScrollViewer.ScrollToEnd();
            }
        }
    }
    
    
    /// <summary>
    /// Handle symbol change for chart data and display
    /// </summary>
    private void OnSymbolChanged(string symbol)
    {
        try
        {
            // Generate new price data for the selected symbol
            _priceData.Clear();
            InitializeSampleData(); // Reinitialize with sample data for now
            
            // Clear SuperNova annotations when changing symbols
            _superNovaAnnotations.Clear();
            
            // Update charts
            UpdateCharts();
            UpdateVolumeChart();
            UpdateIndicatorCharts();
            
            // Update current price display
            if (_priceData.Count > 0)
            {
                var lastPrice = _priceData.Last();
                CurrentPrice = $"${lastPrice.Close:F2}";
                PriceChange = "+0.00%"; // Reset change
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"Error in OnSymbolChanged: {ex.Message}");
        }
    }
    
    #endregion
    
    
}

// Data classes for UI binding
public class PositionData
{
    public string Symbol { get; set; } = string.Empty;
    public string Side { get; set; } = string.Empty;
    public string Size { get; set; } = string.Empty;
    public string PnL { get; set; } = string.Empty;
}

public class AgentStatusDisplay
{
    public string Name { get; set; } = string.Empty;
    public string Status { get; set; } = string.Empty;
    public string Color { get; set; } = string.Empty;
}

/// <summary>
/// SuperNova chart annotation data
/// </summary>
public class SuperNovaChartAnnotation
{
    public SuperNovaRecommendation Recommendation { get; set; } = new SuperNovaRecommendation();
    public DateTime Timestamp { get; set; }
}
