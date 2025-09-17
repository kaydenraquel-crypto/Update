using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Intelligence
{
    /// <summary>
    /// News Sentiment Analysis Agent
    /// Analyzes news sentiment and correlates with price movements for market intelligence
    /// </summary>
    public class NewsSentimentAgent : BaseAgent
    {
        #region Private Fields

        private List<NewsItem> _newsHistory = new List<NewsItem>();
        private List<SentimentScore> _sentimentHistory = new List<SentimentScore>();
        private double _currentPrice = 150.0;
        private DateTime _lastNewsCheck = DateTime.MinValue;
        private MarketSentiment _currentSentiment = MarketSentiment.Neutral;
        private readonly Random _random = new Random();

        #endregion

        #region Parameters

        private int UpdateInterval => (int)(Parameters.GetValueOrDefault("UpdateIntervalMs", 10000)); // 10 seconds
        private string Symbol => (string)(Parameters.GetValueOrDefault("Symbol", "BTCUSDT"));
        private double SentimentThreshold => (double)(Parameters.GetValueOrDefault("SentimentThreshold", 0.6)); // 60%
        private int NewsLookbackMinutes => (int)(Parameters.GetValueOrDefault("NewsLookbackMinutes", 60)); // 1 hour
        private bool EnableTradingSignals => (bool)(Parameters.GetValueOrDefault("EnableTradingSignals", false)); // Analysis only by default
        private double PositionSize => (double)(Parameters.GetValueOrDefault("PositionSize", 50.0)); // Smaller positions for news-based trades
        private double HighImpactMultiplier => (double)(Parameters.GetValueOrDefault("HighImpactMultiplier", 1.5));

        #endregion

        #region Constructor

        public NewsSentimentAgent() : base(
            "News Sentiment Agent",
            "Real-time news sentiment analysis and market impact assessment",
            AgentType.Intelligence)
        {
        }

        #endregion

        #region BaseAgent Implementation

        protected override void InitializeDefaultParameters()
        {
            Parameters["UpdateIntervalMs"] = 10000;
            Parameters["Symbol"] = "BTCUSDT";
            Parameters["SentimentThreshold"] = 0.6;
            Parameters["NewsLookbackMinutes"] = 60;
            Parameters["EnableTradingSignals"] = false; // Intelligence agent, not trading by default
            Parameters["PositionSize"] = 50.0;
            Parameters["HighImpactMultiplier"] = 1.5;

            // Risk management
            MaxPositionSize = 500;
            MaxDailyLoss = 200;
            RiskPerTrade = 0.01; // 1% - conservative for news-based trades
        }

        protected override async Task OnStartAsync()
        {
            Log($"Starting News Sentiment Agent for {Symbol}", LogLevel.Info);
            Log($"Sentiment Threshold: {SentimentThreshold:P0}, Lookback: {NewsLookbackMinutes} mins", LogLevel.Info);
            Log($"Trading Signals: {(EnableTradingSignals ? "ENABLED" : "DISABLED (Analysis Only)")}", LogLevel.Info);

            await InitializeNewsFeeds();
            await Task.CompletedTask;
        }

        protected override async Task OnStopAsync()
        {
            Log("News Sentiment Agent stopped", LogLevel.Info);
            await Task.CompletedTask;
        }

        protected override async Task MainLoop(CancellationToken cancellationToken)
        {
            Log("Starting news sentiment monitoring loop", LogLevel.Info);

            while (!cancellationToken.IsCancellationRequested)
            {
                try
                {
                    if (Status == AgentStatus.Paused)
                    {
                        await Task.Delay(1000, cancellationToken);
                        continue;
                    }

                    // Fetch and analyze news
                    await FetchLatestNews();
                    await AnalyzeSentiment();

                    // Update price context
                    await UpdatePriceData();

                    // Generate insights and potentially trading signals
                    await GenerateInsights();

                    await Task.Delay(UpdateInterval, cancellationToken);
                }
                catch (OperationCanceledException)
                {
                    Log("News sentiment loop cancelled", LogLevel.Info);
                    break;
                }
                catch (Exception ex)
                {
                    Log($"Error in news sentiment loop: {ex.Message}", LogLevel.Error);
                    await Task.Delay(5000, cancellationToken);
                }
            }

            Log("News sentiment monitoring loop ended", LogLevel.Info);
        }

        #endregion

        #region Private Methods

        private async Task InitializeNewsFeeds()
        {
            // Simulate some historical news for context
            var topics = new[] { "earnings", "regulation", "adoption", "partnership", "technology", "market" };
            var sentiments = new[] { MarketSentiment.Bullish, MarketSentiment.Bearish, MarketSentiment.Neutral };

            for (int i = 0; i < 10; i++)
            {
                var newsItem = new NewsItem
                {
                    Id = Guid.NewGuid().ToString(),
                    Title = $"Sample {topics[_random.Next(topics.Length)]} news #{i + 1}",
                    Content = $"This is simulated news content about {Symbol} {topics[_random.Next(topics.Length)]}...",
                    Source = "NewsAPI",
                    Timestamp = DateTime.UtcNow.AddMinutes(-_random.Next(1, 120)),
                    Impact = (NewsImpact)_random.Next(0, 3),
                    Sentiment = sentiments[_random.Next(sentiments.Length)]
                };

                _newsHistory.Add(newsItem);
            }

            Log($"Initialized with {_newsHistory.Count} historical news items", LogLevel.Info);
            await Task.CompletedTask;
        }

        private async Task FetchLatestNews()
        {
            // Simulate fetching real-time news (in production, this would connect to news APIs)
            var shouldGenerateNews = _random.NextDouble() < 0.3; // 30% chance of new news

            if (shouldGenerateNews)
            {
                var newsTypes = new[]
                {
                    ("Breaking: Major institutional adoption announced", MarketSentiment.Bullish, NewsImpact.High),
                    ("Regulatory concerns emerge in key market", MarketSentiment.Bearish, NewsImpact.Medium),
                    ("Technical upgrade completed successfully", MarketSentiment.Bullish, NewsImpact.Low),
                    ("Market analysis shows positive trends", MarketSentiment.Bullish, NewsImpact.Low),
                    ("Concerns raised about market volatility", MarketSentiment.Bearish, NewsImpact.Medium),
                    ("Partnership announcement boosts confidence", MarketSentiment.Bullish, NewsImpact.Medium),
                    ("Economic uncertainty affects markets", MarketSentiment.Bearish, NewsImpact.High),
                    ("Innovation drives market optimism", MarketSentiment.Bullish, NewsImpact.Medium)
                };

                var selectedNews = newsTypes[_random.Next(newsTypes.Length)];

                var newsItem = new NewsItem
                {
                    Id = Guid.NewGuid().ToString(),
                    Title = selectedNews.Item1,
                    Content = $"Detailed analysis of {selectedNews.Item1.ToLower()}...",
                    Source = "NewsAPI",
                    Timestamp = DateTime.UtcNow,
                    Impact = selectedNews.Item3,
                    Sentiment = selectedNews.Item2
                };

                _newsHistory.Add(newsItem);

                // Keep only recent news
                _newsHistory = _newsHistory
                    .Where(n => n.Timestamp > DateTime.UtcNow.AddHours(-24))
                    .OrderByDescending(n => n.Timestamp)
                    .Take(50)
                    .ToList();

                Log($"📰 NEW: {newsItem.Title} | Impact: {newsItem.Impact} | Sentiment: {newsItem.Sentiment}", LogLevel.Info);
            }

            _lastNewsCheck = DateTime.UtcNow;
            await Task.CompletedTask;
        }

        private async Task AnalyzeSentiment()
        {
            var recentNews = _newsHistory
                .Where(n => n.Timestamp > DateTime.UtcNow.AddMinutes(-NewsLookbackMinutes))
                .ToList();

            if (!recentNews.Any())
            {
                _currentSentiment = MarketSentiment.Neutral;
                return;
            }

            // Calculate weighted sentiment score
            var totalWeight = 0.0;
            var totalSentimentScore = 0.0;

            foreach (var news in recentNews)
            {
                var weight = GetNewsWeight(news);
                var sentimentValue = GetSentimentValue(news.Sentiment);

                totalWeight += weight;
                totalSentimentScore += sentimentValue * weight;
            }

            var averageSentiment = totalWeight > 0 ? totalSentimentScore / totalWeight : 0;

            // Determine overall sentiment
            if (averageSentiment > SentimentThreshold)
                _currentSentiment = MarketSentiment.Bullish;
            else if (averageSentiment < -SentimentThreshold)
                _currentSentiment = MarketSentiment.Bearish;
            else
                _currentSentiment = MarketSentiment.Neutral;

            // Store sentiment score
            var sentimentScore = new SentimentScore
            {
                Timestamp = DateTime.UtcNow,
                BullishScore = recentNews.Count(n => n.Sentiment == MarketSentiment.Bullish),
                BearishScore = recentNews.Count(n => n.Sentiment == MarketSentiment.Bearish),
                NeutralScore = recentNews.Count(n => n.Sentiment == MarketSentiment.Neutral),
                OverallSentiment = _currentSentiment,
                ConfidenceLevel = Math.Min(1.0, Math.Abs(averageSentiment)),
                NewsCount = recentNews.Count
            };

            _sentimentHistory.Add(sentimentScore);

            // Keep last 100 sentiment scores
            if (_sentimentHistory.Count > 100)
            {
                _sentimentHistory.RemoveAt(0);
            }

            Log($"📊 Sentiment Analysis: {_currentSentiment} (Score: {averageSentiment:F2}, News: {recentNews.Count})", LogLevel.Info);

            await Task.CompletedTask;
        }

        private double GetNewsWeight(NewsItem news)
        {
            // Weight news based on recency and impact
            var hoursAgo = (DateTime.UtcNow - news.Timestamp).TotalHours;
            var recencyMultiplier = Math.Max(0.1, 1.0 - (hoursAgo / 24.0)); // Decay over 24 hours

            var impactMultiplier = news.Impact switch
            {
                NewsImpact.High => 3.0,
                NewsImpact.Medium => 2.0,
                NewsImpact.Low => 1.0,
                _ => 1.0
            };

            return recencyMultiplier * impactMultiplier;
        }

        private double GetSentimentValue(MarketSentiment sentiment)
        {
            return sentiment switch
            {
                MarketSentiment.Bullish => 1.0,
                MarketSentiment.Bearish => -1.0,
                MarketSentiment.Neutral => 0.0,
                _ => 0.0
            };
        }

        private async Task UpdatePriceData()
        {
            // Simulate price updates influenced by sentiment
            var sentimentImpact = _currentSentiment switch
            {
                MarketSentiment.Bullish => 0.3,
                MarketSentiment.Bearish => -0.3,
                _ => 0.0
            };

            var randomChange = (_random.NextDouble() - 0.5) * 2.0; // -1 to +1
            var change = randomChange + sentimentImpact;

            _currentPrice += change;

            await Task.CompletedTask;
        }

        private async Task GenerateInsights()
        {
            if (!_sentimentHistory.Any()) return;

            var currentSentimentScore = _sentimentHistory.Last();

            // Check for sentiment shifts
            if (_sentimentHistory.Count >= 2)
            {
                var previousSentiment = _sentimentHistory[_sentimentHistory.Count - 2].OverallSentiment;
                
                if (previousSentiment != _currentSentiment)
                {
                    await HandleSentimentShift(previousSentiment, _currentSentiment, currentSentimentScore);
                }
            }

            // Check for high-impact news
            var recentHighImpactNews = _newsHistory
                .Where(n => n.Timestamp > DateTime.UtcNow.AddMinutes(-30) && n.Impact == NewsImpact.High)
                .ToList();

            if (recentHighImpactNews.Any())
            {
                await HandleHighImpactNews(recentHighImpactNews);
            }

            // Generate intelligence reports
            await GenerateIntelligenceReport(currentSentimentScore);
        }

        private async Task HandleSentimentShift(MarketSentiment previous, MarketSentiment current, SentimentScore score)
        {
            var shiftDescription = $"{previous} → {current}";
            Log($"🔄 SENTIMENT SHIFT: {shiftDescription} (Confidence: {score.ConfidenceLevel:P1})", LogLevel.Info);

            // Generate trading signal if enabled
            if (EnableTradingSignals && score.ConfidenceLevel > 0.7)
            {
                await GenerateSentimentBasedSignal(current, score.ConfidenceLevel, "Sentiment shift detected");
            }

            await Task.CompletedTask;
        }

        private async Task HandleHighImpactNews(List<NewsItem> highImpactNews)
        {
            foreach (var news in highImpactNews)
            {
                Log($"🚨 HIGH IMPACT NEWS: {news.Title} | Sentiment: {news.Sentiment}", LogLevel.Info);

                if (EnableTradingSignals)
                {
                    var reason = $"High impact news: {news.Title.Substring(0, Math.Min(50, news.Title.Length))}...";
                    await GenerateSentimentBasedSignal(news.Sentiment, 0.8, reason);
                }
            }

            await Task.CompletedTask;
        }

        private async Task GenerateSentimentBasedSignal(MarketSentiment sentiment, double confidence, string reason)
        {
            if (sentiment == MarketSentiment.Neutral) return;

            var positionSize = PositionSize * confidence;
            if (sentiment == MarketSentiment.Bearish)
            {
                positionSize *= HighImpactMultiplier; // Larger positions for high-conviction news
            }

            var action = sentiment == MarketSentiment.Bullish ? TradeAction.Buy : TradeAction.Sell;
            var fullReason = $"News Sentiment: {reason} (Confidence: {confidence:P1})";

            SendTradeSignal(Symbol, action, _currentPrice, positionSize, fullReason);

            Log($"📈 Trade Signal: {action} {Symbol} @ {_currentPrice:F2} - {fullReason}", LogLevel.Info);

            // Simulate P&L based on sentiment accuracy
            var simulatedPnL = confidence * (sentiment == MarketSentiment.Bullish ? 35 : 25) * (_random.NextDouble() - 0.3);
            UpdatePerformance(simulatedPnL, simulatedPnL > 0);

            await Task.CompletedTask;
        }

        private async Task GenerateIntelligenceReport(SentimentScore score)
        {
            // Generate periodic intelligence reports
            var report = $"Market Intelligence Report - {Symbol}\n" +
                        $"Overall Sentiment: {score.OverallSentiment} ({score.ConfidenceLevel:P1} confidence)\n" +
                        $"News Activity: {score.NewsCount} articles analyzed\n" +
                        $"Sentiment Breakdown: {score.BullishScore} bullish, {score.BearishScore} bearish, {score.NeutralScore} neutral\n" +
                        $"Price: {_currentPrice:F2}";

            Log($"📋 {report.Replace("\n", " | ")}", LogLevel.Info);

            await Task.CompletedTask;
        }

        protected override void OnParametersUpdated()
        {
            Log($"News Sentiment parameters updated - Threshold: {SentimentThreshold:P0}, Lookback: {NewsLookbackMinutes}m", LogLevel.Info);
        }

        #endregion

        #region Public Methods

        public NewsSentimentStatus GetIntelligenceStatus()
        {
            var recentNews = _newsHistory
                .Where(n => n.Timestamp > DateTime.UtcNow.AddMinutes(-NewsLookbackMinutes))
                .ToList();

            var latestSentiment = _sentimentHistory.LastOrDefault();

            return new NewsSentimentStatus
            {
                Symbol = Symbol,
                CurrentPrice = _currentPrice,
                CurrentSentiment = _currentSentiment,
                ConfidenceLevel = latestSentiment?.ConfidenceLevel ?? 0,
                RecentNewsCount = recentNews.Count,
                BullishNewsCount = recentNews.Count(n => n.Sentiment == MarketSentiment.Bullish),
                BearishNewsCount = recentNews.Count(n => n.Sentiment == MarketSentiment.Bearish),
                HighImpactNewsCount = recentNews.Count(n => n.Impact == NewsImpact.High),
                LastNewsUpdate = _lastNewsCheck,
                TradingSignalsEnabled = EnableTradingSignals
            };
        }

        public List<NewsItem> GetRecentNews(int count = 10)
        {
            return _newsHistory
                .OrderByDescending(n => n.Timestamp)
                .Take(count)
                .ToList();
        }

        #endregion
    }

    #region Supporting Classes

    /// <summary>
    /// News item data structure
    /// </summary>
    public class NewsItem
    {
        public string Id { get; set; } = string.Empty;
        public string Title { get; set; } = string.Empty;
        public string Content { get; set; } = string.Empty;
        public string Source { get; set; } = string.Empty;
        public DateTime Timestamp { get; set; }
        public NewsImpact Impact { get; set; }
        public MarketSentiment Sentiment { get; set; }
    }

    /// <summary>
    /// Sentiment score tracking
    /// </summary>
    public class SentimentScore
    {
        public DateTime Timestamp { get; set; }
        public int BullishScore { get; set; }
        public int BearishScore { get; set; }
        public int NeutralScore { get; set; }
        public MarketSentiment OverallSentiment { get; set; }
        public double ConfidenceLevel { get; set; }
        public int NewsCount { get; set; }
    }

    /// <summary>
    /// Market sentiment enumeration
    /// </summary>
    public enum MarketSentiment
    {
        Bearish,
        Neutral,
        Bullish
    }

    /// <summary>
    /// News impact levels
    /// </summary>
    public enum NewsImpact
    {
        Low,
        Medium,
        High
    }

    /// <summary>
    /// News sentiment agent status
    /// </summary>
    public class NewsSentimentStatus
    {
        public string Symbol { get; set; } = string.Empty;
        public double CurrentPrice { get; set; }
        public MarketSentiment CurrentSentiment { get; set; }
        public double ConfidenceLevel { get; set; }
        public int RecentNewsCount { get; set; }
        public int BullishNewsCount { get; set; }
        public int BearishNewsCount { get; set; }
        public int HighImpactNewsCount { get; set; }
        public DateTime LastNewsUpdate { get; set; }
        public bool TradingSignalsEnabled { get; set; }
    }

    #endregion
}
