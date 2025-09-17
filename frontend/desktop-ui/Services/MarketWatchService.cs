using System;
using System.Collections.Generic;
using System.Linq;
using System.Net.Http;
using System.Threading.Tasks;
using Newtonsoft.Json;

namespace NovaSignalDesktop.Services;

public class MarketWatchService
{
    private readonly HttpClient _httpClient;
    private readonly string _polygonApiKey;
    private readonly string _finnhubApiKey;
    private readonly string _basePolygonUrl = "https://api.polygon.io";
    private readonly string _baseFinnhubUrl = "https://finnhub.io/api/v1";
    private readonly List<string> _watchlist;

    public MarketWatchService()
    {
        _httpClient = new HttpClient();
        _polygonApiKey = Environment.GetEnvironmentVariable("POLYGON_API_KEY") ?? "";
        _finnhubApiKey = Environment.GetEnvironmentVariable("FINNHUB_API_KEY") ?? "";
        _watchlist = new List<string> { "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX" }; // Default watchlist
    }

    public async Task<List<WatchlistItem>> GetWatchlistQuotesAsync()
    {
        var quotes = new List<WatchlistItem>();
        
        foreach (var symbol in _watchlist)
        {
            try
            {
                var quote = await GetQuoteAsync(symbol);
                if (quote != null)
                    quotes.Add(quote);
            }
            catch (Exception ex)
            {
                System.Diagnostics.Debug.WriteLine($"Error getting quote for {symbol}: {ex.Message}");
            }
        }
        
        return quotes;
    }

    public async Task<WatchlistItem?> GetQuoteAsync(string symbol)
    {
        try
        {
            // Try Polygon first
            var polygonQuote = await GetPolygonQuoteAsync(symbol);
            if (polygonQuote != null) return polygonQuote;

            // Fallback to Finnhub
            var finnhubQuote = await GetFinnhubQuoteAsync(symbol);
            return finnhubQuote;
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetQuoteAsync error for {symbol}: {ex.Message}");
            return null;
        }
    }

    private async Task<WatchlistItem?> GetPolygonQuoteAsync(string symbol)
    {
        try
        {
            if (string.IsNullOrEmpty(_polygonApiKey)) return null;

            var url = $"{_basePolygonUrl}/v2/aggs/ticker/{symbol}/prev?adjusted=true&apikey={_polygonApiKey}";
            var response = await _httpClient.GetAsync(url);
            
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var polygonResponse = JsonConvert.DeserializeObject<PolygonPrevCloseResponse>(json);
                
                if (polygonResponse?.results?.Any() == true)
                {
                    var result = polygonResponse.results[0];
                    return new WatchlistItem
                    {
                        Symbol = symbol,
                        Price = result.c,
                        Change = result.c - result.o,
                        ChangePercent = ((result.c - result.o) / result.o) * 100,
                        Volume = result.v,
                        High = result.h,
                        Low = result.l,
                        Open = result.o,
                        PreviousClose = result.c,
                        LastUpdated = DateTime.Now,
                        Source = "Polygon"
                    };
                }
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetPolygonQuoteAsync error for {symbol}: {ex.Message}");
        }
        return null;
    }

    private async Task<WatchlistItem?> GetFinnhubQuoteAsync(string symbol)
    {
        try
        {
            if (string.IsNullOrEmpty(_finnhubApiKey)) return null;

            var url = $"{_baseFinnhubUrl}/quote?symbol={symbol}&token={_finnhubApiKey}";
            var response = await _httpClient.GetAsync(url);
            
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var quote = JsonConvert.DeserializeObject<FinnhubQuote>(json);
                
                if (quote != null && quote.c > 0)
                {
                    return new WatchlistItem
                    {
                        Symbol = symbol,
                        Price = quote.c,
                        Change = quote.d,
                        ChangePercent = quote.dp,
                        Volume = 0, // Finnhub doesn't provide volume in quote endpoint
                        High = quote.h,
                        Low = quote.l,
                        Open = quote.o,
                        PreviousClose = quote.pc,
                        LastUpdated = DateTime.Now,
                        Source = "Finnhub"
                    };
                }
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetFinnhubQuoteAsync error for {symbol}: {ex.Message}");
        }
        return null;
    }

    public async Task<MarketOverview> GetMarketOverviewAsync()
    {
        try
        {
            var quotes = await GetWatchlistQuotesAsync();
            
            var gainers = quotes.Where(q => q.ChangePercent > 0).OrderByDescending(q => q.ChangePercent).Take(5).ToList();
            var losers = quotes.Where(q => q.ChangePercent < 0).OrderBy(q => q.ChangePercent).Take(5).ToList();
            var mostActive = quotes.OrderByDescending(q => q.Volume).Take(5).ToList();
            
            return new MarketOverview
            {
                TopGainers = gainers,
                TopLosers = losers,
                MostActive = mostActive,
                TotalWatchlist = quotes.Count,
                AvgChange = quotes.Any() ? quotes.Average(q => q.ChangePercent) : 0,
                LastUpdated = DateTime.Now
            };
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetMarketOverviewAsync error: {ex.Message}");
            return new MarketOverview();
        }
    }

    public async Task<List<ScreenerResult>> RunScreenerAsync(ScreenerCriteria criteria)
    {
        try
        {
            // For demo purposes, using popular stocks
            var symbols = new[] { "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX", "AMD", "CRM", "ORCL", "ADBE", "PYPL", "INTC", "IBM", "UBER", "LYFT", "SNAP", "TWTR", "SPOT" };
            var results = new List<ScreenerResult>();
            
            foreach (var symbol in symbols.Take(10)) // Limit to avoid rate limits
            {
                var quote = await GetQuoteAsync(symbol);
                if (quote != null && MeetsCriteria(quote, criteria))
                {
                    results.Add(new ScreenerResult
                    {
                        Symbol = symbol,
                        Price = quote.Price,
                        ChangePercent = quote.ChangePercent,
                        Volume = quote.Volume,
                        MarketCap = 0, // Would need additional API call
                        PE_Ratio = 0,  // Would need additional API call
                        Score = CalculateScore(quote, criteria)
                    });
                }
            }
            
            return results.OrderByDescending(r => r.Score).ToList();
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"RunScreenerAsync error: {ex.Message}");
            return new List<ScreenerResult>();
        }
    }

    private bool MeetsCriteria(WatchlistItem quote, ScreenerCriteria criteria)
    {
        if (criteria.MinPrice.HasValue && quote.Price < criteria.MinPrice) return false;
        if (criteria.MaxPrice.HasValue && quote.Price > criteria.MaxPrice) return false;
        if (criteria.MinChange.HasValue && quote.ChangePercent < criteria.MinChange) return false;
        if (criteria.MaxChange.HasValue && quote.ChangePercent > criteria.MaxChange) return false;
        if (criteria.MinVolume.HasValue && quote.Volume < criteria.MinVolume) return false;
        
        return true;
    }

    private double CalculateScore(WatchlistItem quote, ScreenerCriteria criteria)
    {
        // Simple scoring algorithm
        double score = 0;
        
        if (criteria.FavorGainers && quote.ChangePercent > 0)
            score += (double)Math.Abs(quote.ChangePercent);
        
        if (criteria.FavorHighVolume && quote.Volume > 1000000)
            score += 10;
            
        if (criteria.FavorMomentum && Math.Abs(quote.ChangePercent) > 2)
            score += 20;
        
        return score;
    }

    public void AddToWatchlist(string symbol)
    {
        if (!_watchlist.Contains(symbol.ToUpper()))
        {
            _watchlist.Add(symbol.ToUpper());
        }
    }

    public void RemoveFromWatchlist(string symbol)
    {
        _watchlist.Remove(symbol.ToUpper());
    }

    public List<string> GetWatchlistSymbols()
    {
        return new List<string>(_watchlist);
    }

    public void Dispose()
    {
        _httpClient?.Dispose();
    }
}

// Data Models
public class WatchlistItem
{
    public string Symbol { get; set; } = "";
    public decimal Price { get; set; }
    public decimal Change { get; set; }
    public decimal ChangePercent { get; set; }
    public long Volume { get; set; }
    public decimal High { get; set; }
    public decimal Low { get; set; }
    public decimal Open { get; set; }
    public decimal PreviousClose { get; set; }
    public DateTime LastUpdated { get; set; }
    public string Source { get; set; } = "";
    
    public string ChangeDisplay => Change >= 0 ? $"+${Change:F2}" : $"-${Math.Abs(Change):F2}";
    public string ChangePercentDisplay => $"{ChangePercent:F2}%";
    public string ChangeColor => Change >= 0 ? "#22C55E" : "#EF4444";
    public string VolumeDisplay => Volume > 1000000 ? $"{Volume / 1000000:F1}M" : $"{Volume / 1000:F0}K";
}

public class MarketOverview
{
    public List<WatchlistItem> TopGainers { get; set; } = new();
    public List<WatchlistItem> TopLosers { get; set; } = new();
    public List<WatchlistItem> MostActive { get; set; } = new();
    public int TotalWatchlist { get; set; }
    public decimal AvgChange { get; set; }
    public DateTime LastUpdated { get; set; }
}

public class ScreenerResult
{
    public string Symbol { get; set; } = "";
    public decimal Price { get; set; }
    public decimal ChangePercent { get; set; }
    public long Volume { get; set; }
    public long MarketCap { get; set; }
    public decimal PE_Ratio { get; set; }
    public double Score { get; set; }
}

public class ScreenerCriteria
{
    public decimal? MinPrice { get; set; }
    public decimal? MaxPrice { get; set; }
    public decimal? MinChange { get; set; }
    public decimal? MaxChange { get; set; }
    public long? MinVolume { get; set; }
    public bool FavorGainers { get; set; }
    public bool FavorHighVolume { get; set; }
    public bool FavorMomentum { get; set; }
}

// API Response Models
public class PolygonPrevCloseResponse
{
    public List<PolygonPrevCloseResult>? results { get; set; }
}

public class PolygonPrevCloseResult
{
    public decimal c { get; set; } // Close
    public decimal h { get; set; } // High
    public decimal l { get; set; } // Low
    public decimal o { get; set; } // Open
    public long v { get; set; }    // Volume
}

public class FinnhubQuote
{
    public decimal c { get; set; }  // Current price
    public decimal d { get; set; }  // Change
    public decimal dp { get; set; } // Percent change
    public decimal h { get; set; }  // High
    public decimal l { get; set; }  // Low
    public decimal o { get; set; }  // Open
    public decimal pc { get; set; } // Previous close
}