using System;
using System.Collections.Generic;
using System.Linq;
using System.Net.Http;
using System.Threading.Tasks;
using Timer = System.Timers.Timer;
using System.Timers;
using Newtonsoft.Json;
using System.Diagnostics;

namespace NovaSignalDesktop.Services
{
    public class MarketDataPoint
    {
        public DateTime Timestamp { get; set; }
        public double Open { get; set; }
        public double High { get; set; }
        public double Low { get; set; }
        public double Close { get; set; }
        public long Volume { get; set; }
        public string Symbol { get; set; } = "";
    }

    public class QuoteData
    {
        public string Symbol { get; set; } = "";
        public double CurrentPrice { get; set; }
        public double Change { get; set; }
        public double ChangePercent { get; set; }
        public long Volume { get; set; }
        public DateTime LastUpdated { get; set; }
    }

    public class MarketNewsItem
    {
        public string Title { get; set; } = "";
        public string Summary { get; set; } = "";
        public string Source { get; set; } = "";
        public DateTime PublishedAt { get; set; }
        public double SentimentScore { get; set; }
        public List<string> Tickers { get; set; } = new();
    }

    public class RealTimeMarketDataService : IDisposable
    {
        private readonly HttpClient _httpClient;
        private readonly Timer _updateTimer;
        private readonly Dictionary<string, List<MarketDataPoint>> _historicalData;
        private readonly Dictionary<string, QuoteData> _currentQuotes;
        private readonly List<MarketNewsItem> _latestNews;

        // Free API endpoints for real market data
        private readonly string _coinGeckoBaseUrl = "https://api.coingecko.com/api/v3";
        private readonly string _finnhubBaseUrl = "https://finnhub.io/api/v1";
        private readonly string _alphavantageBaseUrl = "https://www.alphavantage.co/query";
        private readonly string _polygonBaseUrl = "https://api.polygon.io";
        private readonly string _finnhubKey = "demo"; // You can get free key from finnhub.io
        private readonly string _polygonKey = ""; // Add your Polygon.io API key here for better data

        public event Action<string, MarketDataPoint>? OnNewDataPoint;
        public event Action<string, QuoteData>? OnQuoteUpdate;
        public event Action<List<MarketNewsItem>>? OnNewsUpdate;

        public RealTimeMarketDataService()
        {
            _httpClient = new HttpClient();
            _historicalData = new Dictionary<string, List<MarketDataPoint>>();
            _currentQuotes = new Dictionary<string, QuoteData>();
            _latestNews = new List<MarketNewsItem>();

            // Update every 5 seconds for real-time feel (adjust based on API limits)
            _updateTimer = new Timer(5000);
            _updateTimer.Elapsed += UpdateTimer_Elapsed;
            _updateTimer.AutoReset = true;
        }

        public void StartRealTimeUpdates(List<string> symbols)
        {
            foreach (var symbol in symbols)
            {
                if (!_historicalData.ContainsKey(symbol))
                {
                    _historicalData[symbol] = new List<MarketDataPoint>();
                }
            }
            _updateTimer.Start();
            Debug.WriteLine($"Started real-time updates for {symbols.Count} symbols");
        }

        public void StopRealTimeUpdates()
        {
            _updateTimer.Stop();
            Debug.WriteLine("Stopped real-time updates");
        }

        private async void UpdateTimer_Elapsed(object? sender, ElapsedEventArgs e)
        {
            try
            {
                var symbols = _historicalData.Keys.ToList();

                // Update quotes for all symbols
                await UpdateQuotesAsync(symbols);

                // Generate new data points (simulated real-time data)
                await GenerateRealTimeDataAsync(symbols);

                // Update news every 30 seconds
                if (DateTime.Now.Second % 30 == 0)
                {
                    await UpdateNewsAsync();
                }
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"Real-time update error: {ex.Message}");
            }
        }

        private async Task UpdateQuotesAsync(List<string> symbols)
        {
            foreach (var symbol in symbols)
            {
                try
                {
                    // For demo purposes, we'll simulate real-time price movements
                    // In production, replace with actual API calls
                    var quote = await GetSimulatedQuoteAsync(symbol);
                    _currentQuotes[symbol] = quote;
                    OnQuoteUpdate?.Invoke(symbol, quote);
                }
                catch (Exception ex)
                {
                    Debug.WriteLine($"Quote update error for {symbol}: {ex.Message}");
                }
            }
        }

        private async Task<QuoteData> GetSimulatedQuoteAsync(string symbol)
        {
            try
            {
                // Try to get real data first, fallback to simulation if API fails
                var realQuote = await GetRealQuoteAsync(symbol);
                if (realQuote != null)
                    return realQuote;
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"API call failed for {symbol}, using simulation: {ex.Message}");
            }

            // Fallback to simulation with updated realistic prices
            await Task.Delay(50);
            var random = new Random();
            var basePrice = GetCurrentRealisticPriceForSymbol(symbol);

            var volatility = 0.002;
            var change = (random.NextDouble() - 0.5) * 2 * volatility;
            var currentPrice = basePrice * (1 + change);

            var changeAmount = currentPrice - basePrice;
            var changePercent = (changeAmount / basePrice) * 100;

            return new QuoteData
            {
                Symbol = symbol,
                CurrentPrice = currentPrice,
                Change = changeAmount,
                ChangePercent = changePercent,
                Volume = random.Next(1000000, 10000000),
                LastUpdated = DateTime.Now
            };
        }

        private async Task<QuoteData?> GetRealQuoteAsync(string symbol)
        {
            try
            {
                // Try Polygon.io first if API key is available
                if (!string.IsNullOrEmpty(_polygonKey))
                {
                    var polygonQuote = await GetPolygonQuoteAsync(symbol);
                    if (polygonQuote != null) return polygonQuote;
                }

                // Handle crypto symbols differently
                if (symbol == "BTC" || symbol == "ETH" || symbol == "DOGE")
                {
                    return await GetCryptoQuoteAsync(symbol);
                }

                // For stocks, try multiple free APIs
                return await GetStockQuoteAsync(symbol);
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"Error fetching real quote for {symbol}: {ex.Message}");
                return null;
            }
        }

        private async Task<QuoteData?> GetCryptoQuoteAsync(string symbol)
        {
            try
            {
                var coinId = symbol.ToLower() switch
                {
                    "btc" => "bitcoin",
                    "eth" => "ethereum",
                    "doge" => "dogecoin",
                    _ => symbol.ToLower()
                };

                var url = $"{_coinGeckoBaseUrl}/simple/price?ids={coinId}&vs_currencies=usd&include_24hr_change=true";
                var response = await _httpClient.GetStringAsync(url);

                if (!string.IsNullOrEmpty(response))
                {
                    dynamic data = JsonConvert.DeserializeObject(response);
                    if (data != null && data[coinId] != null)
                    {
                        var price = (double)data[coinId]["usd"];
                        var change24h = data[coinId]["usd_24h_change"] != null ? (double)data[coinId]["usd_24h_change"] : 0.0;

                        return new QuoteData
                        {
                            Symbol = symbol,
                            CurrentPrice = price,
                            Change = 0, // We don't have absolute change, only percentage
                            ChangePercent = change24h,
                            Volume = 0, // CoinGecko simple API doesn't include volume
                            LastUpdated = DateTime.Now
                        };
                    }
                }
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"CoinGecko API error for {symbol}: {ex.Message}");
            }

            return null;
        }

        private async Task<QuoteData?> GetStockQuoteAsync(string symbol)
        {
            try
            {
                // Using Yahoo Finance alternative free API (no key required)
                var url = $"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}";

                var response = await _httpClient.GetStringAsync(url);
                if (!string.IsNullOrEmpty(response))
                {
                    dynamic data = JsonConvert.DeserializeObject(response);
                    if (data?.chart?.result?[0] != null)
                    {
                        var result = data.chart.result[0];
                        var meta = result.meta;
                        var currentPrice = (double)meta.regularMarketPrice;
                        var previousClose = (double)meta.previousClose;

                        var change = currentPrice - previousClose;
                        var changePercent = (change / previousClose) * 100;

                        return new QuoteData
                        {
                            Symbol = symbol,
                            CurrentPrice = currentPrice,
                            Change = change,
                            ChangePercent = changePercent,
                            Volume = meta.regularMarketVolume != null ? (long)meta.regularMarketVolume : 0,
                            LastUpdated = DateTime.Now
                        };
                    }
                }
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"Yahoo Finance API error for {symbol}: {ex.Message}");
            }

            return null;
        }

        private async Task<QuoteData?> GetPolygonQuoteAsync(string symbol)
        {
            try
            {
                // Handle crypto symbols for Polygon
                if (symbol == "BTC" || symbol == "ETH" || symbol == "DOGE")
                {
                    var cryptoSymbol = symbol switch
                    {
                        "BTC" => "X:BTCUSD",
                        "ETH" => "X:ETHUSD",
                        "DOGE" => "X:DOGEUSD",
                        _ => $"X:{symbol}USD"
                    };

                    var url = $"{_polygonBaseUrl}/v2/last/trade/{cryptoSymbol}?apikey={_polygonKey}";
                    var response = await _httpClient.GetStringAsync(url);

                    if (!string.IsNullOrEmpty(response))
                    {
                        dynamic data = JsonConvert.DeserializeObject(response);
                        if (data?.status == "OK" && data?.results != null)
                        {
                            var price = (double)data.results.p;

                            return new QuoteData
                            {
                                Symbol = symbol,
                                CurrentPrice = price,
                                Change = 0, // Would need previous close for accurate change
                                ChangePercent = 0,
                                Volume = data.results.s != null ? (long)data.results.s : 0,
                                LastUpdated = DateTime.Now
                            };
                        }
                    }
                }
                else
                {
                    // Stock quote from Polygon
                    var url = $"{_polygonBaseUrl}/v2/last/trade/{symbol}?apikey={_polygonKey}";
                    var response = await _httpClient.GetStringAsync(url);

                    if (!string.IsNullOrEmpty(response))
                    {
                        dynamic data = JsonConvert.DeserializeObject(response);
                        if (data?.status == "OK" && data?.results != null)
                        {
                            var price = (double)data.results.p;

                            // Get previous close for change calculation
                            var prevCloseUrl = $"{_polygonBaseUrl}/v2/aggs/ticker/{symbol}/prev?adjusted=true&apikey={_polygonKey}";
                            var prevResponse = await _httpClient.GetStringAsync(prevCloseUrl);
                            var previousClose = price; // Default fallback

                            if (!string.IsNullOrEmpty(prevResponse))
                            {
                                dynamic prevData = JsonConvert.DeserializeObject(prevResponse);
                                if (prevData?.status == "OK" && prevData?.results?.Length > 0)
                                {
                                    previousClose = (double)prevData.results[0].c;
                                }
                            }

                            var change = price - previousClose;
                            var changePercent = (change / previousClose) * 100;

                            return new QuoteData
                            {
                                Symbol = symbol,
                                CurrentPrice = price,
                                Change = change,
                                ChangePercent = changePercent,
                                Volume = data.results.s != null ? (long)data.results.s : 0,
                                LastUpdated = DateTime.Now
                            };
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"Polygon API error for {symbol}: {ex.Message}");
            }

            return null;
        }

        private async Task GenerateRealTimeDataAsync(List<string> symbols)
        {
            foreach (var symbol in symbols)
            {
                try
                {
                    var lastPoint = _historicalData[symbol].LastOrDefault();
                    var currentTime = DateTime.Now;

                    // Only add new point if enough time has passed (simulate 1-minute candles)
                    if (lastPoint == null || (currentTime - lastPoint.Timestamp).TotalMinutes >= 1)
                    {
                        var newPoint = await GenerateRealisticDataPoint(symbol, lastPoint, currentTime);
                        _historicalData[symbol].Add(newPoint);

                        // Keep only last 500 points to manage memory
                        if (_historicalData[symbol].Count > 500)
                        {
                            _historicalData[symbol].RemoveAt(0);
                        }

                        OnNewDataPoint?.Invoke(symbol, newPoint);
                    }
                }
                catch (Exception ex)
                {
                    Debug.WriteLine($"Data generation error for {symbol}: {ex.Message}");
                }
            }
        }

        private async Task<MarketDataPoint> GenerateRealisticDataPoint(string symbol, MarketDataPoint? lastPoint, DateTime timestamp)
        {
            await Task.Delay(10);

            var random = new Random();
            var basePrice = lastPoint?.Close ?? GetCurrentRealisticPriceForSymbol(symbol);

            // Generate realistic OHLC data
            var volatility = GetVolatilityForSymbol(symbol);
            var trend = random.NextDouble() - 0.5; // Random walk

            var open = basePrice;
            var change = trend * volatility * basePrice;
            var close = open + change;

            // Generate high and low based on intrabar volatility
            var intrabarRange = volatility * basePrice * 0.5;
            var high = Math.Max(open, close) + random.NextDouble() * intrabarRange;
            var low = Math.Min(open, close) - random.NextDouble() * intrabarRange;

            var volume = random.Next(100000, 2000000);

            return new MarketDataPoint
            {
                Symbol = symbol,
                Timestamp = timestamp,
                Open = open,
                High = high,
                Low = low,
                Close = close,
                Volume = volume
            };
        }

        private async Task UpdateNewsAsync()
        {
            try
            {
                // Simulate news updates
                var newNews = await GenerateSimulatedNewsAsync();
                _latestNews.Clear();
                _latestNews.AddRange(newNews);
                OnNewsUpdate?.Invoke(_latestNews);
            }
            catch (Exception ex)
            {
                Debug.WriteLine($"News update error: {ex.Message}");
            }
        }

        private async Task<List<MarketNewsItem>> GenerateSimulatedNewsAsync()
        {
            await Task.Delay(100);

            var random = new Random();
            var headlines = new[]
            {
                "Tech Stocks Rally on Positive Earnings",
                "Federal Reserve Signals Interest Rate Changes",
                "Market Volatility Increases Amid Economic Uncertainty",
                "Energy Sector Sees Strong Performance",
                "Healthcare Stocks Gain on Breakthrough Research",
                "Cryptocurrency Market Shows Mixed Signals",
                "Consumer Spending Data Exceeds Expectations",
                "Manufacturing Index Reaches New High"
            };

            var sources = new[] { "Reuters", "Bloomberg", "MarketWatch", "CNBC", "Financial Times" };
            var symbols = new[] { "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META" };

            var news = new List<MarketNewsItem>();
            var newsCount = random.Next(3, 8);

            for (int i = 0; i < newsCount; i++)
            {
                var headline = headlines[random.Next(headlines.Length)];
                var source = sources[random.Next(sources.Length)];
                var sentiment = (random.NextDouble() - 0.5) * 200; // -100 to +100
                var relevantSymbols = symbols.OrderBy(x => random.Next()).Take(random.Next(1, 4)).ToList();

                news.Add(new MarketNewsItem
                {
                    Title = headline,
                    Summary = $"Market analysis suggests {headline.ToLower()} with potential impact on major indices.",
                    Source = source,
                    PublishedAt = DateTime.Now.AddMinutes(-random.Next(0, 300)),
                    SentimentScore = sentiment,
                    Tickers = relevantSymbols
                });
            }

            return news;
        }

        public List<MarketDataPoint> GetHistoricalData(string symbol, int maxPoints = 200)
        {
            if (_historicalData.ContainsKey(symbol))
            {
                var data = _historicalData[symbol];
                return data.TakeLast(maxPoints).ToList();
            }
            return new List<MarketDataPoint>();
        }

        public QuoteData? GetCurrentQuote(string symbol)
        {
            return _currentQuotes.ContainsKey(symbol) ? _currentQuotes[symbol] : null;
        }

        public List<MarketNewsItem> GetLatestNews()
        {
            return _latestNews.ToList();
        }

        private double GetCurrentRealisticPriceForSymbol(string symbol)
        {
            // Updated to current realistic prices as of 2024/2025
            return symbol switch
            {
                "AAPL" => 230.0,
                "MSFT" => 420.0,
                "GOOGL" => 160.0,
                "AMZN" => 180.0,
                "TSLA" => 350.0,
                "NVDA" => 880.0,
                "META" => 520.0,
                "NFLX" => 680.0,
                "ADBE" => 620.0,
                "CRM" => 280.0,
                "BTC" => 115000.0,   // Bitcoin around $115k+ currently
                "ETH" => 3500.0,    // Ethereum around $3.5k
                "DOGE" => 0.40,     // Dogecoin around $0.40
                _ => 100.0
            };
        }

        private double GetVolatilityForSymbol(string symbol)
        {
            return symbol switch
            {
                "BTC" => 0.080,   // Very high crypto volatility
                "ETH" => 0.090,   // Very high crypto volatility
                "DOGE" => 0.150,  // Extremely high meme coin volatility
                "TSLA" => 0.035,  // Higher volatility
                "NVDA" => 0.030,
                "META" => 0.025,
                "NFLX" => 0.025,
                "AAPL" => 0.015,
                "MSFT" => 0.015,
                "GOOGL" => 0.020,
                "AMZN" => 0.020,
                _ => 0.020
            };
        }

        public void SetPolygonApiKey(string apiKey)
        {
            // Use reflection to set the private field (for configuration purposes)
            var field = typeof(RealTimeMarketDataService).GetField("_polygonKey",
                System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance);
            field?.SetValue(this, apiKey);

            if (!string.IsNullOrEmpty(apiKey))
            {
                Debug.WriteLine("✅ Polygon.io API key configured - enhanced data source available");
            }
        }

        public bool IsPolygonEnabled => !string.IsNullOrEmpty(_polygonKey);

        public void Dispose()
        {
            _updateTimer?.Stop();
            _updateTimer?.Dispose();
            _httpClient?.Dispose();
        }
    }
}