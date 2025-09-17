using System;
using System.Collections.Generic;
using System.Linq;
using System.Net.Http;
using System.Text;
using System.Threading.Tasks;
using Newtonsoft.Json;

namespace NovaSignalDesktop.Services;

public class AlpacaService
{
    private readonly HttpClient _httpClient;
    private readonly string _apiKey;
    private readonly string _apiSecret;
    private readonly string _baseUrl;

    public AlpacaService()
    {
        _httpClient = new HttpClient();
        _apiKey = Environment.GetEnvironmentVariable("ALPACA_API_KEY") ?? "";
        _apiSecret = Environment.GetEnvironmentVariable("ALPACA_API_SECRET") ?? "";
        _baseUrl = Environment.GetEnvironmentVariable("ALPACA_BASE_URL") ?? "https://paper-api.alpaca.markets";

        if (!string.IsNullOrEmpty(_apiKey) && !string.IsNullOrEmpty(_apiSecret))
        {
            _httpClient.DefaultRequestHeaders.Add("APCA-API-KEY-ID", _apiKey);
            _httpClient.DefaultRequestHeaders.Add("APCA-API-SECRET-KEY", _apiSecret);
        }
    }

    public async Task<AlpacaAccount?> GetAccountAsync()
    {
        try
        {
            var response = await _httpClient.GetAsync($"{_baseUrl}/v2/account");
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                return JsonConvert.DeserializeObject<AlpacaAccount>(json);
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetAccountAsync error: {ex.Message}");
        }
        return null;
    }

    public async Task<List<AlpacaPosition>> GetPositionsAsync()
    {
        try
        {
            var response = await _httpClient.GetAsync($"{_baseUrl}/v2/positions");
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                return JsonConvert.DeserializeObject<List<AlpacaPosition>>(json) ?? new List<AlpacaPosition>();
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetPositionsAsync error: {ex.Message}");
        }
        return new List<AlpacaPosition>();
    }

    public async Task<List<AlpacaOrder>> GetOrdersAsync(string? status = null, int limit = 50)
    {
        try
        {
            var url = $"{_baseUrl}/v2/orders?limit={limit}";
            if (!string.IsNullOrEmpty(status))
                url += $"&status={status}";

            var response = await _httpClient.GetAsync(url);
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                return JsonConvert.DeserializeObject<List<AlpacaOrder>>(json) ?? new List<AlpacaOrder>();
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetOrdersAsync error: {ex.Message}");
        }
        return new List<AlpacaOrder>();
    }

    public async Task<AlpacaOrder?> SubmitOrderAsync(string symbol, decimal quantity, string side, string type = "market", string timeInForce = "day", decimal? limitPrice = null)
    {
        try
        {
            var orderRequest = new
            {
                symbol = symbol,
                qty = quantity.ToString(),
                side = side, // "buy" or "sell"
                type = type, // "market", "limit", "stop", etc.
                time_in_force = timeInForce, // "day", "gtc", etc.
                limit_price = limitPrice?.ToString()
            };

            var json = JsonConvert.SerializeObject(orderRequest);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync($"{_baseUrl}/v2/orders", content);
            if (response.IsSuccessStatusCode)
            {
                var responseJson = await response.Content.ReadAsStringAsync();
                return JsonConvert.DeserializeObject<AlpacaOrder>(responseJson);
            }
            else
            {
                var error = await response.Content.ReadAsStringAsync();
                System.Diagnostics.Debug.WriteLine($"SubmitOrderAsync failed: {response.StatusCode} - {error}");
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"SubmitOrderAsync error: {ex.Message}");
        }
        return null;
    }

    public async Task<bool> CancelOrderAsync(string orderId)
    {
        try
        {
            var response = await _httpClient.DeleteAsync($"{_baseUrl}/v2/orders/{orderId}");
            return response.IsSuccessStatusCode;
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"CancelOrderAsync error: {ex.Message}");
            return false;
        }
    }

    public async Task<AlpacaQuote?> GetQuoteAsync(string symbol)
    {
        try
        {
            var response = await _httpClient.GetAsync($"{_baseUrl}/v2/stocks/{symbol}/quotes/latest");
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var quoteResponse = JsonConvert.DeserializeObject<AlpacaQuoteResponse>(json);
                return quoteResponse?.quote;
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetQuoteAsync error: {ex.Message}");
        }
        return null;
    }

    public async Task<List<OptionsContract>> GetOptionsChainAsync(string underlyingSymbol, DateTime? expiration = null)
    {
        try
        {
            var url = $"{_baseUrl}/v2/options/contracts?underlying_symbol={underlyingSymbol}";
            if (expiration.HasValue)
                url += $"&expiration_date={expiration.Value:yyyy-MM-dd}";

            var response = await _httpClient.GetAsync(url);
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var contractsResponse = JsonConvert.DeserializeObject<OptionsContractsResponse>(json);
                return contractsResponse?.option_contracts ?? new List<OptionsContract>();
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetOptionsChainAsync error: {ex.Message}");
        }
        return new List<OptionsContract>();
    }

    public async Task<List<DateTime>> GetOptionsExpirationsAsync(string underlyingSymbol)
    {
        try
        {
            var contracts = await GetOptionsChainAsync(underlyingSymbol);
            return contracts.Select(c => c.ExpirationDate).Distinct().OrderBy(d => d).ToList();
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetOptionsExpirationsAsync error: {ex.Message}");
        }
        return new List<DateTime>();
    }

    public async Task<OptionsQuote?> GetOptionsQuoteAsync(string optionSymbol)
    {
        try
        {
            var response = await _httpClient.GetAsync($"{_baseUrl}/v2/options/{optionSymbol}/quotes/latest");
            if (response.IsSuccessStatusCode)
            {
                var json = await response.Content.ReadAsStringAsync();
                var quoteResponse = JsonConvert.DeserializeObject<OptionsQuoteResponse>(json);
                return quoteResponse?.quote;
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"GetOptionsQuoteAsync error: {ex.Message}");
        }
        return null;
    }

    public async Task<AlpacaOrder?> SubmitOptionsOrderAsync(string optionSymbol, decimal quantity, string side, string type = "market", string timeInForce = "day", decimal? limitPrice = null)
    {
        try
        {
            var orderRequest = new
            {
                symbol = optionSymbol,
                qty = quantity.ToString(),
                side = side, // "buy_to_open", "sell_to_close", "buy_to_close", "sell_to_open"
                type = type, // "market", "limit"
                time_in_force = timeInForce,
                limit_price = limitPrice?.ToString(),
                order_class = "simple",
                asset_class = "option"
            };

            var json = JsonConvert.SerializeObject(orderRequest);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync($"{_baseUrl}/v2/orders", content);
            if (response.IsSuccessStatusCode)
            {
                var responseJson = await response.Content.ReadAsStringAsync();
                return JsonConvert.DeserializeObject<AlpacaOrder>(responseJson);
            }
            else
            {
                var error = await response.Content.ReadAsStringAsync();
                System.Diagnostics.Debug.WriteLine($"SubmitOptionsOrderAsync failed: {response.StatusCode} - {error}");
            }
        }
        catch (Exception ex)
        {
            System.Diagnostics.Debug.WriteLine($"SubmitOptionsOrderAsync error: {ex.Message}");
        }
        return null;
    }

    public void Dispose()
    {
        _httpClient?.Dispose();
    }
}

public class AlpacaAccount
{
    [JsonProperty("id")]
    public string Id { get; set; } = "";

    [JsonProperty("account_number")]
    public string AccountNumber { get; set; } = "";

    [JsonProperty("status")]
    public string Status { get; set; } = "";

    [JsonProperty("cash")]
    public decimal Cash { get; set; }

    [JsonProperty("portfolio_value")]
    public decimal PortfolioValue { get; set; }

    [JsonProperty("buying_power")]
    public decimal BuyingPower { get; set; }

    [JsonProperty("equity")]
    public decimal Equity { get; set; }

    [JsonProperty("last_equity")]
    public decimal LastEquity { get; set; }

    [JsonProperty("multiplier")]
    public decimal Multiplier { get; set; }

    [JsonProperty("day_trade_count")]
    public int DayTradeCount { get; set; }

    [JsonProperty("pattern_day_trader")]
    public bool PatternDayTrader { get; set; }
}

public class AlpacaPosition
{
    [JsonProperty("asset_id")]
    public string AssetId { get; set; } = "";

    [JsonProperty("symbol")]
    public string Symbol { get; set; } = "";

    [JsonProperty("exchange")]
    public string Exchange { get; set; } = "";

    [JsonProperty("asset_class")]
    public string AssetClass { get; set; } = "";

    [JsonProperty("qty")]
    public decimal Quantity { get; set; }

    [JsonProperty("avg_entry_price")]
    public decimal AvgEntryPrice { get; set; }

    [JsonProperty("side")]
    public string Side { get; set; } = "";

    [JsonProperty("market_value")]
    public decimal MarketValue { get; set; }

    [JsonProperty("cost_basis")]
    public decimal CostBasis { get; set; }

    [JsonProperty("unrealized_pl")]
    public decimal UnrealizedPnL { get; set; }

    [JsonProperty("unrealized_plpc")]
    public decimal UnrealizedPnLPercent { get; set; }

    [JsonProperty("current_price")]
    public decimal CurrentPrice { get; set; }
}

public class AlpacaOrder
{
    [JsonProperty("id")]
    public string Id { get; set; } = "";

    [JsonProperty("client_order_id")]
    public string ClientOrderId { get; set; } = "";

    [JsonProperty("created_at")]
    public DateTime CreatedAt { get; set; }

    [JsonProperty("updated_at")]
    public DateTime UpdatedAt { get; set; }

    [JsonProperty("submitted_at")]
    public DateTime? SubmittedAt { get; set; }

    [JsonProperty("filled_at")]
    public DateTime? FilledAt { get; set; }

    [JsonProperty("expired_at")]
    public DateTime? ExpiredAt { get; set; }

    [JsonProperty("canceled_at")]
    public DateTime? CanceledAt { get; set; }

    [JsonProperty("asset_id")]
    public string AssetId { get; set; } = "";

    [JsonProperty("symbol")]
    public string Symbol { get; set; } = "";

    [JsonProperty("asset_class")]
    public string AssetClass { get; set; } = "";

    [JsonProperty("qty")]
    public decimal Quantity { get; set; }

    [JsonProperty("filled_qty")]
    public decimal FilledQuantity { get; set; }

    [JsonProperty("type")]
    public string Type { get; set; } = "";

    [JsonProperty("side")]
    public string Side { get; set; } = "";

    [JsonProperty("time_in_force")]
    public string TimeInForce { get; set; } = "";

    [JsonProperty("limit_price")]
    public decimal? LimitPrice { get; set; }

    [JsonProperty("stop_price")]
    public decimal? StopPrice { get; set; }

    [JsonProperty("status")]
    public string Status { get; set; } = "";

    [JsonProperty("extended_hours")]
    public bool ExtendedHours { get; set; }

    [JsonProperty("legs")]
    public List<AlpacaOrderLeg>? Legs { get; set; }

    [JsonProperty("trail_price")]
    public decimal? TrailPrice { get; set; }

    [JsonProperty("trail_percent")]
    public decimal? TrailPercent { get; set; }

    [JsonProperty("hwm")]
    public decimal? HighWaterMark { get; set; }
}

public class AlpacaOrderLeg
{
    [JsonProperty("id")]
    public string Id { get; set; } = "";

    [JsonProperty("side")]
    public string Side { get; set; } = "";

    [JsonProperty("symbol")]
    public string Symbol { get; set; } = "";

    [JsonProperty("qty")]
    public decimal Quantity { get; set; }
}

public class AlpacaQuote
{
    [JsonProperty("timeframe")]
    public string Timeframe { get; set; } = "";

    [JsonProperty("timestamp")]
    public DateTime Timestamp { get; set; }

    [JsonProperty("bid")]
    public decimal Bid { get; set; }

    [JsonProperty("ask")]
    public decimal Ask { get; set; }

    [JsonProperty("bid_size")]
    public int BidSize { get; set; }

    [JsonProperty("ask_size")]
    public int AskSize { get; set; }
}

public class AlpacaQuoteResponse
{
    [JsonProperty("quote")]
    public AlpacaQuote quote { get; set; } = new AlpacaQuote();
}

public class OptionsContract
{
    [JsonProperty("id")]
    public string Id { get; set; } = "";

    [JsonProperty("symbol")]
    public string Symbol { get; set; } = "";

    [JsonProperty("name")]
    public string Name { get; set; } = "";

    [JsonProperty("status")]
    public string Status { get; set; } = "";

    [JsonProperty("tradable")]
    public bool Tradable { get; set; }

    [JsonProperty("expiration_date")]
    public DateTime ExpirationDate { get; set; }

    [JsonProperty("root_symbol")]
    public string RootSymbol { get; set; } = "";

    [JsonProperty("underlying_symbol")]
    public string UnderlyingSymbol { get; set; } = "";

    [JsonProperty("underlying_asset_id")]
    public string UnderlyingAssetId { get; set; } = "";

    [JsonProperty("type")]
    public string Type { get; set; } = ""; // "call" or "put"

    [JsonProperty("style")]
    public string Style { get; set; } = ""; // "american" or "european"

    [JsonProperty("strike_price")]
    public decimal StrikePrice { get; set; }

    [JsonProperty("multiplier")]
    public decimal Multiplier { get; set; } = 100;

    [JsonProperty("size")]
    public decimal Size { get; set; } = 100;

    [JsonProperty("open_interest")]
    public int? OpenInterest { get; set; }

    [JsonProperty("open_interest_date")]
    public DateTime? OpenInterestDate { get; set; }

    [JsonProperty("close_price")]
    public decimal? ClosePrice { get; set; }

    [JsonProperty("close_price_date")]
    public DateTime? ClosePriceDate { get; set; }
}

public class OptionsContractsResponse
{
    [JsonProperty("option_contracts")]
    public List<OptionsContract> option_contracts { get; set; } = new List<OptionsContract>();

    [JsonProperty("next_page_token")]
    public string? NextPageToken { get; set; }
}

public class OptionsQuote
{
    [JsonProperty("timeframe")]
    public string Timeframe { get; set; } = "";

    [JsonProperty("timestamp")]
    public DateTime Timestamp { get; set; }

    [JsonProperty("bid")]
    public decimal Bid { get; set; }

    [JsonProperty("ask")]
    public decimal Ask { get; set; }

    [JsonProperty("bid_size")]
    public int BidSize { get; set; }

    [JsonProperty("ask_size")]
    public int AskSize { get; set; }

    [JsonProperty("last_trade")]
    public OptionsLastTrade? LastTrade { get; set; }

    [JsonProperty("implied_volatility")]
    public decimal? ImpliedVolatility { get; set; }

    [JsonProperty("delta")]
    public decimal? Delta { get; set; }

    [JsonProperty("gamma")]
    public decimal? Gamma { get; set; }

    [JsonProperty("theta")]
    public decimal? Theta { get; set; }

    [JsonProperty("vega")]
    public decimal? Vega { get; set; }
}

public class OptionsLastTrade
{
    [JsonProperty("price")]
    public decimal Price { get; set; }

    [JsonProperty("size")]
    public int Size { get; set; }

    [JsonProperty("timestamp")]
    public DateTime Timestamp { get; set; }
}

public class OptionsQuoteResponse
{
    [JsonProperty("quote")]
    public OptionsQuote quote { get; set; } = new OptionsQuote();
}