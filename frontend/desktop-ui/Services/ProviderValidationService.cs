using System;
using System.Net.Http;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services;

public static class ProviderValidationService
{
    private static readonly HttpClient _http = new HttpClient
    {
        Timeout = TimeSpan.FromSeconds(10)
    };

    public static async Task<(bool ok, string message)> DeepValidateAsync(string providerId, Func<string, string?> getKey)
    {
        try
        {
            switch (providerId)
            {
                case "alphavantage":
                {
                    var key = getKey("ALPHAVANTAGE_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    var url = $"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol=IBM&apikey={Uri.EscapeDataString(key!)}";
                    using var resp = await _http.GetAsync(url);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "finnhub":
                {
                    var key = getKey("FINNHUB_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    var url = $"https://finnhub.io/api/v1/quote?symbol=AAPL&token={Uri.EscapeDataString(key!)}";
                    using var resp = await _http.GetAsync(url);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "polygon":
                {
                    var key = getKey("POLYGON_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    var url = $"https://api.polygon.io/v2/aggs/ticker/AAPL/range/1/day/2020-06-01/2020-06-17?apiKey={Uri.EscapeDataString(key!)}";
                    using var resp = await _http.GetAsync(url);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "tiingo":
                {
                    var key = getKey("TIINGO_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    var url = $"https://api.tiingo.com/tiingo/daily/aapl?token={Uri.EscapeDataString(key!)}";
                    using var resp = await _http.GetAsync(url);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "iex":
                {
                    var key = getKey("IEX_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    var url = $"https://cloud.iexapis.com/stable/ref-data/symbols?token={Uri.EscapeDataString(key!)}";
                    using var resp = await _http.GetAsync(url);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "twelvedata":
                {
                    var key = getKey("TWELVEDATA_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    var url = $"https://api.twelvedata.com/price?symbol=AAPL&apikey={Uri.EscapeDataString(key!)}";
                    using var resp = await _http.GetAsync(url);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "fmp":
                {
                    var key = getKey("FMP_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    var url = $"https://financialmodelingprep.com/api/v3/profile/AAPL?apikey={Uri.EscapeDataString(key!)}";
                    using var resp = await _http.GetAsync(url);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "newsapi":
                {
                    var key = getKey("NEWSAPI_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    var url = $"https://newsapi.org/v2/top-headlines?country=us&apiKey={Uri.EscapeDataString(key!)}";
                    using var resp = await _http.GetAsync(url);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "openai":
                {
                    var key = getKey("OPENAI_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    using var req = new HttpRequestMessage(HttpMethod.Get, "https://api.openai.com/v1/models");
                    req.Headers.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", key);
                    using var resp = await _http.SendAsync(req);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                case "alpaca":
                {
                    var key = getKey("ALPACA_API_KEY");
                    var secret = getKey("ALPACA_API_SECRET");
                    var baseUrl = getKey("ALPACA_BASE_URL") ?? "https://paper-api.alpaca.markets";
                    if (string.IsNullOrWhiteSpace(key) || string.IsNullOrWhiteSpace(secret)) return (false, "Missing key/secret");
                    using var req = new HttpRequestMessage(HttpMethod.Get, $"{baseUrl.TrimEnd('/')}/v2/account");
                    req.Headers.Add("APCA-API-KEY-ID", key);
                    req.Headers.Add("APCA-API-SECRET-KEY", secret);
                    using var resp = await _http.SendAsync(req);
                    if (resp.IsSuccessStatusCode)
                    {
                        return (true, "✅ Paper trading account connected");
                    }
                    return (false, $"HTTP {(int)resp.StatusCode} - Check your API credentials");
                }
                case "anthropic":
                {
                    var key = getKey("CLAUDE_API_KEY");
                    if (string.IsNullOrWhiteSpace(key)) return (false, "No key set");
                    using var req = new HttpRequestMessage(HttpMethod.Get, "https://api.anthropic.com/v1/models");
                    req.Headers.Add("x-api-key", key);
                    req.Headers.Add("anthropic-version", "2023-06-01");
                    using var resp = await _http.SendAsync(req);
                    return (resp.IsSuccessStatusCode, $"HTTP {(int)resp.StatusCode}");
                }
                default:
                    return (false, "No deep validation implemented for this provider");
            }
        }
        catch (Exception ex)
        {
            return (false, ex.Message);
        }
    }
}
