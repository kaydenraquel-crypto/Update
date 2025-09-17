using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services.Agents;

public class PredictionResult
{
    public string Symbol { get; set; } = string.Empty;
    public string Prediction { get; set; } = string.Empty;
    public double Confidence { get; set; }
    public string Timeframe { get; set; } = string.Empty;
    public double PredictedPrice { get; set; }
    public double CurrentPrice { get; set; }
    public string Reasoning { get; set; } = string.Empty;
    public DateTime GeneratedAt { get; set; }
}

public class PredictionAgent : IAgent
{
    public string Id => "ai-predictor";
    public string Name => "AI Market Predictor";
    public string Description => "Generates AI-powered market predictions using machine learning models and technical analysis";
    public AgentState State { get; private set; } = AgentState.Stopped;
    public string[] RequestedTokens => new[] { "market-data-read", "predictions-write", "ml-models-read" };

    public event Action<string>? Log;
    public event Action<List<PredictionResult>>? OnPredictionsGenerated;

    private readonly RealTimeMarketDataService _marketDataService;
    private CancellationTokenSource? _cts;
    private DateTime _lastPrediction = DateTime.MinValue;
    private readonly Dictionary<string, List<MarketDataPoint>> _priceHistory = new();
    private readonly List<PredictionResult> _recentPredictions = new();

    public PredictionAgent(RealTimeMarketDataService marketDataService)
    {
        _marketDataService = marketDataService;
        _marketDataService.OnNewDataPoint += OnNewMarketData;
    }

    public async Task<bool> StartAsync(CancellationToken ct = default)
    {
        if (State == AgentState.Running || State == AgentState.Starting) return true;
        
        _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        State = AgentState.Starting;
        Log?.Invoke("🤖 AI Prediction Agent starting...");
        
        _ = Task.Run(GeneratePredictionsAsync, _cts.Token);
        State = AgentState.Running;
        
        Log?.Invoke("✅ AI Predictor active - analyzing market patterns");
        return true;
    }

    public Task StopAsync(CancellationToken ct = default)
    {
        try { _cts?.Cancel(); } catch { }
        State = AgentState.Stopped;
        Log?.Invoke("🛑 AI Prediction Agent stopped");
        return Task.CompletedTask;
    }

    private void OnNewMarketData(string symbol, MarketDataPoint dataPoint)
    {
        if (!_priceHistory.ContainsKey(symbol))
            _priceHistory[symbol] = new List<MarketDataPoint>();
            
        _priceHistory[symbol].Add(dataPoint);
        
        // Keep only last 100 points for analysis
        if (_priceHistory[symbol].Count > 100)
            _priceHistory[symbol].RemoveAt(0);
    }

    private async Task GeneratePredictionsAsync()
    {
        try
        {
            while (!_cts?.Token.IsCancellationRequested == true)
            {
                if (DateTime.Now - _lastPrediction >= TimeSpan.FromMinutes(5))
                {
                    await RunPredictionCycleAsync();
                    _lastPrediction = DateTime.Now;
                }
                
                await Task.Delay(TimeSpan.FromMinutes(1), _cts.Token);
            }
        }
        catch (OperationCanceledException)
        {
            Log?.Invoke("🤖 AI prediction cycle cancelled");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Prediction error: {ex.Message}");
            State = AgentState.Error;
        }
    }

    private async Task RunPredictionCycleAsync()
    {
        try
        {
            Log?.Invoke("🧠 Running AI prediction cycle...");
            
            var predictions = new List<PredictionResult>();
            var symbols = new[] { "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META" };
            
            foreach (var symbol in symbols)
            {
                if (_priceHistory.ContainsKey(symbol) && _priceHistory[symbol].Count >= 20)
                {
                    var prediction = await GeneratePredictionForSymbolAsync(symbol);
                    if (prediction != null)
                    {
                        predictions.Add(prediction);
                    }
                }
                
                await Task.Delay(100, _cts.Token); // Rate limiting
            }
            
            _recentPredictions.Clear();
            _recentPredictions.AddRange(predictions);
            
            if (predictions.Any())
            {
                Log?.Invoke($"🎯 Generated {predictions.Count} AI predictions:");
                foreach (var pred in predictions.OrderByDescending(p => p.Confidence))
                {
                    var direction = pred.PredictedPrice > pred.CurrentPrice ? "📈" : "📉";
                    var change = Math.Abs((pred.PredictedPrice - pred.CurrentPrice) / pred.CurrentPrice * 100);
                    Log?.Invoke($"{direction} {pred.Symbol}: {pred.Prediction} (±{change:F1}%, confidence: {pred.Confidence:F0}%)");
                }
                
                OnPredictionsGenerated?.Invoke(predictions);
            }
            else
            {
                Log?.Invoke("🤖 Insufficient data for predictions - collecting more market data...");
            }
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Prediction cycle failed: {ex.Message}");
        }
    }

    private async Task<PredictionResult?> GeneratePredictionForSymbolAsync(string symbol)
    {
        try
        {
            var history = _priceHistory[symbol];
            var latest = history.Last();
            
            await Task.Delay(200); // Simulate AI processing time
            
            // Simulate advanced ML prediction model
            var prediction = await RunMLModelAsync(symbol, history);
            
            return prediction;
        }
        catch
        {
            return null;
        }
    }

    private async Task<PredictionResult> RunMLModelAsync(string symbol, List<MarketDataPoint> history)
    {
        await Task.Delay(100); // Simulate model inference
        
        var random = new Random();
        var latest = history.Last();
        var recentPrices = history.TakeLast(20).Select(h => h.Close).ToArray();
        
        // Simulate technical analysis features
        var sma20 = recentPrices.Average();
        var volatility = CalculateVolatility(recentPrices);
        var momentum = (latest.Close - history[^10].Close) / history[^10].Close;
        var rsi = CalculateRSI(recentPrices);
        
        // Simulate ML model prediction
        var trendStrength = Math.Abs(momentum) * 100;
        var confidence = Math.Min(95, 60 + trendStrength + (rsi > 70 || rsi < 30 ? 15 : 0));
        
        // Generate prediction based on "model"
        var priceChange = momentum * (1 + random.NextDouble() * 0.5);
        var predictedPrice = latest.Close * (1 + priceChange);
        
        var prediction = momentum > 0.02 ? "BULLISH" :
                        momentum < -0.02 ? "BEARISH" : "NEUTRAL";
        
        var reasoning = GenerateReasoning(momentum, rsi, volatility, sma20, latest.Close);
        
        return new PredictionResult
        {
            Symbol = symbol,
            Prediction = prediction,
            Confidence = confidence,
            Timeframe = "1-4 hours",
            PredictedPrice = predictedPrice,
            CurrentPrice = latest.Close,
            Reasoning = reasoning,
            GeneratedAt = DateTime.Now
        };
    }

    private double CalculateVolatility(double[] prices)
    {
        if (prices.Length < 2) return 0;
        
        var returns = new double[prices.Length - 1];
        for (int i = 1; i < prices.Length; i++)
        {
            returns[i - 1] = Math.Log(prices[i] / prices[i - 1]);
        }
        
        var mean = returns.Average();
        var variance = returns.Sum(r => Math.Pow(r - mean, 2)) / returns.Length;
        return Math.Sqrt(variance) * Math.Sqrt(252) * 100; // Annualized volatility
    }

    private double CalculateRSI(double[] prices)
    {
        if (prices.Length < 14) return 50;
        
        var gains = new List<double>();
        var losses = new List<double>();
        
        for (int i = 1; i < prices.Length; i++)
        {
            var change = prices[i] - prices[i - 1];
            gains.Add(change > 0 ? change : 0);
            losses.Add(change < 0 ? Math.Abs(change) : 0);
        }
        
        var avgGain = gains.TakeLast(14).Average();
        var avgLoss = losses.TakeLast(14).Average();
        
        if (avgLoss == 0) return 100;
        
        var rs = avgGain / avgLoss;
        return 100 - (100 / (1 + rs));
    }

    private string GenerateReasoning(double momentum, double rsi, double volatility, double sma20, double currentPrice)
    {
        var factors = new List<string>();
        
        if (momentum > 0.02)
            factors.Add("strong upward momentum");
        else if (momentum < -0.02)
            factors.Add("negative momentum trend");
            
        if (rsi > 70)
            factors.Add("overbought conditions (RSI)");
        else if (rsi < 30)
            factors.Add("oversold conditions (RSI)");
            
        if (currentPrice > sma20 * 1.02)
            factors.Add("trading above 20-day moving average");
        else if (currentPrice < sma20 * 0.98)
            factors.Add("trading below 20-day moving average");
            
        if (volatility > 30)
            factors.Add("high volatility environment");
        else if (volatility < 15)
            factors.Add("low volatility conditions");
        
        return factors.Any() ? 
            $"Based on {string.Join(", ", factors)}" : 
            "Mixed signals from technical indicators";
    }

    public List<PredictionResult> GetRecentPredictions() => _recentPredictions.ToList();
}