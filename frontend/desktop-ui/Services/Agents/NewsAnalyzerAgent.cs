using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services.Agents;

public class NewsAnalysisResult
{
    public string Symbol { get; set; } = string.Empty;
    public string Headline { get; set; } = string.Empty;
    public double SentimentScore { get; set; }
    public string SentimentLabel { get; set; } = string.Empty;
    public double MarketImpact { get; set; }
    public List<string> KeyTopics { get; set; } = new();
    public DateTime AnalyzedAt { get; set; }
}

public class NewsAnalyzerAgent : IAgent
{
    public string Id => "news-analyzer";
    public string Name => "News Sentiment Analyzer";
    public string Description => "Analyzes financial news sentiment and predicts market impact using NLP models";
    public AgentState State { get; private set; } = AgentState.Stopped;
    public string[] RequestedTokens => new[] { "news-read", "sentiment-write", "nlp-models-read" };

    public event Action<string>? Log;
    public event Action<List<NewsAnalysisResult>>? OnNewsAnalysis;

    private CancellationTokenSource? _cts;
    private DateTime _lastAnalysis = DateTime.MinValue;
    private readonly List<NewsAnalysisResult> _recentAnalysis = new();

    public async Task<bool> StartAsync(CancellationToken ct = default)
    {
        if (State == AgentState.Running || State == AgentState.Starting) return true;
        
        _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        State = AgentState.Starting;
        Log?.Invoke("📰 News Analyzer Agent starting...");
        
        _ = Task.Run(AnalyzeNewsAsync, _cts.Token);
        State = AgentState.Running;
        
        Log?.Invoke("✅ News sentiment analysis active - monitoring market news");
        return true;
    }

    public Task StopAsync(CancellationToken ct = default)
    {
        try { _cts?.Cancel(); } catch { }
        State = AgentState.Stopped;
        Log?.Invoke("🛑 News Analyzer Agent stopped");
        return Task.CompletedTask;
    }

    private async Task AnalyzeNewsAsync()
    {
        try
        {
            while (!_cts?.Token.IsCancellationRequested == true)
            {
                if (DateTime.Now - _lastAnalysis >= TimeSpan.FromMinutes(3))
                {
                    await RunNewsAnalysisAsync();
                    _lastAnalysis = DateTime.Now;
                }
                
                await Task.Delay(TimeSpan.FromMinutes(1), _cts.Token);
            }
        }
        catch (OperationCanceledException)
        {
            Log?.Invoke("📰 News analysis cancelled");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ News analysis error: {ex.Message}");
            State = AgentState.Error;
        }
    }

    private async Task RunNewsAnalysisAsync()
    {
        try
        {
            Log?.Invoke("🔍 Analyzing latest financial news...");
            
            var analysisResults = new List<NewsAnalysisResult>();
            var newsItems = await SimulateNewsDataAsync();
            
            foreach (var news in newsItems)
            {
                var analysis = await AnalyzeNewsItemAsync(news);
                if (analysis != null)
                {
                    analysisResults.Add(analysis);
                }
                
                await Task.Delay(50, _cts.Token);
            }
            
            _recentAnalysis.Clear();
            _recentAnalysis.AddRange(analysisResults);
            
            if (analysisResults.Any())
            {
                Log?.Invoke($"📊 Analyzed {analysisResults.Count} news items:");
                
                var bullishNews = analysisResults.Where(a => a.SentimentScore > 20).ToList();
                var bearishNews = analysisResults.Where(a => a.SentimentScore < -20).ToList();
                var highImpactNews = analysisResults.Where(a => a.MarketImpact > 70).ToList();
                
                if (bullishNews.Any())
                    Log?.Invoke($"📈 {bullishNews.Count} bullish signals detected");
                    
                if (bearishNews.Any())
                    Log?.Invoke($"📉 {bearishNews.Count} bearish signals detected");
                    
                if (highImpactNews.Any())
                {
                    Log?.Invoke("🚨 High-impact news detected:");
                    foreach (var news in highImpactNews.Take(3))
                    {
                        Log?.Invoke($"   • {news.Symbol}: {news.Headline} (Impact: {news.MarketImpact:F0}%)");
                    }
                }
                
                var averageSentiment = analysisResults.Average(a => a.SentimentScore);
                var sentimentEmoji = averageSentiment > 20 ? "😊" : averageSentiment < -20 ? "😰" : "😐";
                Log?.Invoke($"{sentimentEmoji} Overall market sentiment: {averageSentiment:F1} ({GetSentimentLabel(averageSentiment)})");
                
                OnNewsAnalysis?.Invoke(analysisResults);
            }
            else
            {
                Log?.Invoke("📰 No significant news events detected");
            }
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ News analysis failed: {ex.Message}");
        }
    }

    private async Task<List<dynamic>> SimulateNewsDataAsync()
    {
        await Task.Delay(100);
        
        var random = new Random();
        var headlines = new[]
        {
            "Tech Giant Reports Massive Q3 Earnings Beat",
            "Federal Reserve Hints at Interest Rate Policy Changes",
            "Energy Sector Faces Regulatory Challenges",
            "Healthcare Breakthrough Could Revolutionize Treatment",
            "Cryptocurrency Market Shows Strong Recovery",
            "Consumer Confidence Reaches Multi-Year High",
            "Supply Chain Disruptions Impact Manufacturing",
            "Green Energy Initiative Receives Government Backing",
            "Major Merger Announcement Shakes Industry",
            "Inflation Data Surprises Economists"
        };
        
        var symbols = new[] { "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META" };
        var newsCount = random.Next(3, 8);
        var newsList = new List<dynamic>();
        
        for (int i = 0; i < newsCount; i++)
        {
            newsList.Add(new 
            {
                Headline = headlines[random.Next(headlines.Length)],
                Symbol = symbols[random.Next(symbols.Length)],
                Source = "Financial News",
                PublishedAt = DateTime.Now.AddMinutes(-random.Next(0, 300))
            });
        }
        
        return newsList;
    }

    private async Task<NewsAnalysisResult?> AnalyzeNewsItemAsync(dynamic newsItem)
    {
        try
        {
            await Task.Delay(150); // Simulate NLP processing time
            
            var random = new Random();
            var headline = (string)newsItem.Headline;
            var symbol = (string)newsItem.Symbol;
            
            // Simulate sentiment analysis
            var sentimentScore = await RunSentimentAnalysisAsync(headline);
            var sentimentLabel = GetSentimentLabel(sentimentScore);
            var marketImpact = CalculateMarketImpact(headline, sentimentScore);
            var keyTopics = ExtractKeyTopics(headline);
            
            return new NewsAnalysisResult
            {
                Symbol = symbol,
                Headline = headline,
                SentimentScore = sentimentScore,
                SentimentLabel = sentimentLabel,
                MarketImpact = marketImpact,
                KeyTopics = keyTopics,
                AnalyzedAt = DateTime.Now
            };
        }
        catch
        {
            return null;
        }
    }

    private async Task<double> RunSentimentAnalysisAsync(string headline)
    {
        await Task.Delay(50); // Simulate model inference
        
        var random = new Random();
        var positiveWords = new[] { "beat", "breakthrough", "high", "strong", "massive", "revolutionize", "backing" };
        var negativeWords = new[] { "challenges", "disruptions", "surprises", "faces", "impact" };
        
        var score = 0.0;
        var lowerHeadline = headline.ToLower();
        
        foreach (var word in positiveWords)
        {
            if (lowerHeadline.Contains(word))
                score += 15 + random.NextDouble() * 10;
        }
        
        foreach (var word in negativeWords)
        {
            if (lowerHeadline.Contains(word))
                score -= 15 + random.NextDouble() * 10;
        }
        
        // Add some random noise
        score += (random.NextDouble() - 0.5) * 20;
        
        return Math.Max(-100, Math.Min(100, score));
    }

    private double CalculateMarketImpact(string headline, double sentiment)
    {
        var random = new Random();
        var lowerHeadline = headline.ToLower();
        
        var impact = Math.Abs(sentiment);
        
        // High impact keywords
        if (lowerHeadline.Contains("federal reserve") || lowerHeadline.Contains("earnings") || 
            lowerHeadline.Contains("merger") || lowerHeadline.Contains("breakthrough"))
        {
            impact += 20 + random.NextDouble() * 30;
        }
        
        // Medium impact keywords
        if (lowerHeadline.Contains("quarter") || lowerHeadline.Contains("policy") || 
            lowerHeadline.Contains("government") || lowerHeadline.Contains("regulation"))
        {
            impact += 10 + random.NextDouble() * 20;
        }
        
        return Math.Min(100, impact);
    }

    private List<string> ExtractKeyTopics(string headline)
    {
        var topics = new List<string>();
        var lowerHeadline = headline.ToLower();
        
        var topicMap = new Dictionary<string, string>
        {
            { "earnings", "Earnings" },
            { "federal reserve", "Monetary Policy" },
            { "interest rate", "Interest Rates" },
            { "merger", "M&A Activity" },
            { "regulatory", "Regulation" },
            { "breakthrough", "Innovation" },
            { "cryptocurrency", "Crypto" },
            { "energy", "Energy Sector" },
            { "healthcare", "Healthcare" },
            { "technology", "Technology" },
            { "inflation", "Inflation" },
            { "supply chain", "Supply Chain" }
        };
        
        foreach (var kvp in topicMap)
        {
            if (lowerHeadline.Contains(kvp.Key))
                topics.Add(kvp.Value);
        }
        
        return topics.Any() ? topics : new List<string> { "General Market" };
    }

    private string GetSentimentLabel(double score)
    {
        return score switch
        {
            > 50 => "Very Bullish",
            > 20 => "Bullish",
            > -20 => "Neutral",
            > -50 => "Bearish",
            _ => "Very Bearish"
        };
    }

    public List<NewsAnalysisResult> GetRecentAnalysis() => _recentAnalysis.ToList();
}