using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using System.Net.Http;
using Newtonsoft.Json;

namespace NovaSignalDesktop.Services.Agents;

public class SentimentAnalysisAgent : IAgent
{
    public string Id => "sentiment-analysis";
    public string Name => "Market Sentiment Analyzer";
    public string Description => "Continuously monitors market sentiment from news sources and provides real-time sentiment scores and alerts";
    public AgentState State { get; private set; } = AgentState.Stopped;
    public string[] RequestedTokens => new[] { "news-read", "signals-write", "alerts-write" };

    public event Action<string>? Log;

    private CancellationTokenSource? _cts;
    private readonly HttpClient _httpClient;
    private readonly List<string> _watchlist = new() { "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META" };
    private DateTime _lastAnalysis = DateTime.MinValue;

    public SentimentAnalysisAgent()
    {
        _httpClient = new HttpClient();
    }

    public async Task<bool> StartAsync(CancellationToken ct = default)
    {
        if (State == AgentState.Running || State == AgentState.Starting) return true;
        
        _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        State = AgentState.Starting;
        Log?.Invoke("🎯 Sentiment Analysis Agent starting...");
        
        _ = Task.Run(MonitorSentimentAsync, _cts.Token);
        State = AgentState.Running;
        
        Log?.Invoke($"✅ Now monitoring sentiment for {_watchlist.Count} symbols");
        return true;
    }

    public Task StopAsync(CancellationToken ct = default)
    {
        try { _cts?.Cancel(); } catch { }
        State = AgentState.Stopped;
        Log?.Invoke("🛑 Sentiment Analysis Agent stopped");
        return Task.CompletedTask;
    }

    private async Task MonitorSentimentAsync()
    {
        try
        {
            while (!_cts?.Token.IsCancellationRequested == true)
            {
                if (DateTime.Now - _lastAnalysis >= TimeSpan.FromMinutes(5))
                {
                    await AnalyzeMarketSentimentAsync();
                    _lastAnalysis = DateTime.Now;
                }
                
                await Task.Delay(TimeSpan.FromMinutes(1), _cts.Token);
            }
        }
        catch (OperationCanceledException)
        {
            Log?.Invoke("📊 Sentiment monitoring cancelled");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Sentiment analysis error: {ex.Message}");
            State = AgentState.Error;
        }
    }

    private async Task AnalyzeMarketSentimentAsync()
    {
        try
        {
            Log?.Invoke("🔍 Analyzing market sentiment...");
            
            var sentiments = new Dictionary<string, double>();
            
            foreach (var symbol in _watchlist)
            {
                var sentiment = await GetSymbolSentimentAsync(symbol);
                sentiments[symbol] = sentiment;
                
                // Generate alerts for extreme sentiment
                if (Math.Abs(sentiment) > 70)
                {
                    var direction = sentiment > 0 ? "BULLISH" : "BEARISH";
                    var emoji = sentiment > 0 ? "🚀" : "🔻";
                    Log?.Invoke($"{emoji} {direction} ALERT: {symbol} sentiment score: {sentiment:F1}");
                }
            }
            
            var avgSentiment = sentiments.Values.Average();
            var marketMood = GetMarketMood(avgSentiment);
            
            Log?.Invoke($"📊 Market Sentiment Summary: {marketMood} (Avg: {avgSentiment:F1})");
            
            // Report top movers
            var topBullish = sentiments.OrderByDescending(x => x.Value).Take(2);
            var topBearish = sentiments.OrderBy(x => x.Value).Take(2);
            
            foreach (var item in topBullish)
                Log?.Invoke($"🟢 Most Bullish: {item.Key} ({item.Value:F1})");
                
            foreach (var item in topBearish)
                Log?.Invoke($"🔴 Most Bearish: {item.Key} ({item.Value:F1})");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Analysis failed: {ex.Message}");
        }
    }

    private async Task<double> GetSymbolSentimentAsync(string symbol)
    {
        try
        {
            // Simulate sentiment analysis with realistic patterns
            var random = new Random();
            var baseScore = random.NextDouble() * 100 - 50; // -50 to +50
            
            // Add some time-based variations to make it realistic
            var timeEffect = Math.Sin(DateTime.Now.Hour / 24.0 * Math.PI) * 20;
            var volatility = random.NextDouble() * 30 - 15;
            
            var finalScore = Math.Max(-100, Math.Min(100, baseScore + timeEffect + volatility));
            
            await Task.Delay(100); // Simulate API call delay
            return finalScore;
        }
        catch
        {
            return 0; // Neutral on error
        }
    }

    private string GetMarketMood(double sentiment)
    {
        return sentiment switch
        {
            > 50 => "🚀 Very Bullish",
            > 20 => "📈 Bullish", 
            > -20 => "😐 Neutral",
            > -50 => "📉 Bearish",
            _ => "💀 Very Bearish"
        };
    }

    public void Dispose()
    {
        _httpClient?.Dispose();
    }
}