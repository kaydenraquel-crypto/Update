using System;
using System.Collections.Generic;
using System.Linq;
using System.Net.Http;
using System.Text;
using System.Threading.Tasks;
using Newtonsoft.Json;

namespace NovaSignalDesktop.Services;

public class NewsService
{
    private readonly HttpClient _httpClient;
    private readonly string _polygonApiKey;
    private readonly string _finnhubApiKey;
    private readonly string _basePolygonUrl = "https://api.polygon.io";
    private readonly string _baseFinnhubUrl = "https://finnhub.io/api/v1";

    public NewsService()
    {
        _httpClient = new HttpClient();
        _polygonApiKey = Environment.GetEnvironmentVariable("POLYGON_API_KEY") ?? "";
        _finnhubApiKey = Environment.GetEnvironmentVariable("FINNHUB_API_KEY") ?? "";
    }

    public async Task<List<NewsItem>> GetMarketNewsAsync(string? ticker = null, int limit = 50)
    {
        var allNews = new List<NewsItem>();

        try
        {
            // Get news from Polygon
            var polygonNews = await GetPolygonNewsAsync(ticker, limit / 2);
            allNews.AddRange(polygonNews);

            // Get news from Finnhub
            var finnhubNews = await GetFinnhubNewsAsync(ticker, limit / 2);
            allNews.AddRange(finnhubNews);

            // Sort by publish time descending and limit results
            return allNews
                .OrderByDescending(n => n.PublishedAt)
                .Take(limit)
                .ToList();
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetMarketNewsAsync error: {ex.Message}");
            return new List<NewsItem>();
        }
    }

    private async Task<List<NewsItem>> GetPolygonNewsAsync(string? ticker, int limit)
    {
        try
        {
            if (string.IsNullOrEmpty(_polygonApiKey)) return new List<NewsItem>();

            var url = $"{_basePolygonUrl}/v2/reference/news?limit={limit}&apikey={_polygonApiKey}";
            if (!string.IsNullOrEmpty(ticker))
                url += $"&ticker={ticker}";

            var response = await _httpClient.GetAsync(url);
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var polygonResponse = JsonConvert.DeserializeObject<PolygonNewsResponse>(json);
                
                return polygonResponse?.results?.Select(r => new NewsItem
                {
                    Title = r.title ?? "",
                    Summary = r.description ?? "",
                    Source = r.publisher?.name ?? "Polygon",
                    PublishedAt = DateTime.TryParse(r.published_utc, out var date) ? date : DateTime.Now,
                    Url = r.article_url ?? "",
                    Tickers = r.tickers?.ToList() ?? new List<string>(),
                    SentimentScore = CalculateSentiment(r.title, r.description),
                    ImageUrl = r.image_url
                }).ToList() ?? new List<NewsItem>();
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetPolygonNewsAsync error: {ex.Message}");
        }
        return new List<NewsItem>();
    }

    private async Task<List<NewsItem>> GetFinnhubNewsAsync(string? ticker, int limit)
    {
        try
        {
            if (string.IsNullOrEmpty(_finnhubApiKey)) return new List<NewsItem>();

            var url = ticker != null 
                ? $"{_baseFinnhubUrl}/company-news?symbol={ticker}&from={(DateTime.Now.AddDays(-7)):yyyy-MM-dd}&to={DateTime.Now:yyyy-MM-dd}&token={_finnhubApiKey}"
                : $"{_baseFinnhubUrl}/news?category=general&token={_finnhubApiKey}";

            var response = await _httpClient.GetAsync(url);
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var finnhubNews = JsonConvert.DeserializeObject<List<FinnhubNewsItem>>(json);
                
                return finnhubNews?.Take(limit).Select(f => new NewsItem
                {
                    Title = f.headline ?? "",
                    Summary = f.summary ?? "",
                    Source = f.source ?? "Finnhub",
                    PublishedAt = DateTimeOffset.FromUnixTimeSeconds(f.datetime).DateTime,
                    Url = f.url ?? "",
                    Tickers = new List<string> { ticker ?? "" }.Where(t => !string.IsNullOrEmpty(t)).ToList(),
                    SentimentScore = CalculateSentiment(f.headline, f.summary),
                    ImageUrl = f.image
                }).ToList() ?? new List<NewsItem>();
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetFinnhubNewsAsync error: {ex.Message}");
        }
        return new List<NewsItem>();
    }

    public async Task<SentimentOverview> GetSentimentOverviewAsync()
    {
        try
        {
            var recentNews = await GetMarketNewsAsync(limit: 100);
            
            var positive = recentNews.Count(n => n.SentimentScore > 20);
            var negative = recentNews.Count(n => n.SentimentScore < -20);
            var neutral = recentNews.Count - positive - negative;
            
            var averageSentiment = recentNews.Any() ? recentNews.Average(n => n.SentimentScore) : 0;
            
            return new SentimentOverview
            {
                OverallScore = (int)Math.Round(averageSentiment),
                NewsVolume = recentNews.Count,
                PositiveCount = positive,
                NegativeCount = negative,
                NeutralCount = neutral,
                MarketImpact = DetermineMarketImpact(averageSentiment, recentNews.Count),
                LastUpdated = DateTime.Now
            };
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetSentimentOverviewAsync error: {ex.Message}");
            return new SentimentOverview();
        }
    }

    private double CalculateSentiment(string? title, string? description)
    {
        // Simple sentiment analysis based on keywords
        var text = $"{title} {description}".ToLower();
        
        var positiveWords = new[] { "growth", "profit", "gain", "rise", "up", "strong", "beat", "positive", "good", "excellent", "surge", "rally", "bullish" };
        var negativeWords = new[] { "loss", "decline", "fall", "down", "weak", "miss", "negative", "bad", "poor", "drop", "crash", "bearish", "concern" };
        
        var positiveCount = positiveWords.Count(word => text.Contains(word));
        var negativeCount = negativeWords.Count(word => text.Contains(word));
        
        // Return score between -100 and 100
        var sentiment = (positiveCount - negativeCount) * 25;
        return Math.Max(-100, Math.Min(100, sentiment));
    }

    private string DetermineMarketImpact(double sentiment, int volume)
    {
        if (Math.Abs(sentiment) > 50 && volume > 50)
            return "High";
        else if (Math.Abs(sentiment) > 25 && volume > 25)
            return "Medium";
        else
            return "Low";
    }

    public void Dispose()
    {
        _httpClient?.Dispose();
    }
}

// Data Models
public class NewsItem
{
    public string Title { get; set; } = "";
    public string Summary { get; set; } = "";
    public string Source { get; set; } = "";
    public DateTime PublishedAt { get; set; }
    public string Url { get; set; } = "";
    public List<string> Tickers { get; set; } = new();
    public double SentimentScore { get; set; }
    public string? ImageUrl { get; set; }
    
    public string TimeAgo
    {
        get
        {
            var timeSpan = DateTime.Now - PublishedAt;
            if (timeSpan.TotalMinutes < 60)
                return $"{(int)timeSpan.TotalMinutes}m ago";
            else if (timeSpan.TotalHours < 24)
                return $"{(int)timeSpan.TotalHours}h ago";
            else
                return $"{(int)timeSpan.TotalDays}d ago";
        }
    }
    
    public string SentimentLabel
    {
        get
        {
            if (SentimentScore > 50) return "Very Positive";
            if (SentimentScore > 20) return "Positive";
            if (SentimentScore > -20) return "Neutral";
            if (SentimentScore > -50) return "Negative";
            return "Very Negative";
        }
    }
    
    public string SentimentColor
    {
        get
        {
            if (SentimentScore > 20) return "#22C55E";
            if (SentimentScore > -20) return "#6B7280";
            return "#EF4444";
        }
    }
}

public class SentimentOverview
{
    public int OverallScore { get; set; }
    public int NewsVolume { get; set; }
    public int PositiveCount { get; set; }
    public int NegativeCount { get; set; }
    public int NeutralCount { get; set; }
    public string MarketImpact { get; set; } = "Low";
    public DateTime LastUpdated { get; set; }
}

// API Response Models
public class PolygonNewsResponse
{
    public List<PolygonNewsItem>? results { get; set; }
}

public class PolygonNewsItem
{
    public string? title { get; set; }
    public string? description { get; set; }
    public PolygonPublisher? publisher { get; set; }
    public string? published_utc { get; set; }
    public string? article_url { get; set; }
    public string[]? tickers { get; set; }
    public string? image_url { get; set; }
}

public class PolygonPublisher
{
    public string? name { get; set; }
}

public class FinnhubNewsItem
{
    public string? headline { get; set; }
    public string? summary { get; set; }
    public string? source { get; set; }
    public long datetime { get; set; }
    public string? url { get; set; }
    public string? image { get; set; }
}