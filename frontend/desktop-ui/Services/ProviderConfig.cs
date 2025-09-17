using System;
using System.Collections.Generic;
using System.Linq;
using NovaSignalDesktop.Models;

namespace NovaSignalDesktop.Services;

public static class ProviderConfig
{
    public static List<ApiProvider> GetAllProviders()
    {
        return new List<ApiProvider>
        {
            // AI/LLM Providers
            new ApiProvider
            {
                Id = "anthropic",
                DisplayName = "Anthropic Claude",
                Category = "LLM",
                Icon = "🧠",
                Pricing = "Paid",
                WebsiteUrl = "https://console.anthropic.com/",
                KeyFields = new List<string> { "CLAUDE_API_KEY" },
                Description = "Advanced AI language model for natural conversation and analysis",
                Notes = "Currently active in SuperNova system",
                Tips = "Get API key from console.anthropic.com → Create Key"
            },
            new ApiProvider
            {
                Id = "openai",
                DisplayName = "OpenAI GPT",
                Category = "LLM", 
                Icon = "🤖",
                Pricing = "Paid",
                WebsiteUrl = "https://platform.openai.com/api-keys",
                KeyFields = new List<string> { "OPENAI_API_KEY" },
                Description = "GPT models for backup AI functionality and additional features",
                RateLimits = "Varies by tier (3 RPM free → 3500 RPM paid)",
                Tips = "Create account → API Keys → Create new secret key"
            },

            // Market Data Providers
            new ApiProvider
            {
                Id = "polygon",
                DisplayName = "Polygon.io",
                Category = "Data",
                Icon = "📈",
                Pricing = "Freemium",
                WebsiteUrl = "https://polygon.io/dashboard",
                KeyFields = new List<string> { "POLYGON_API_KEY" },
                Description = "Real-time and historical market data for stocks, options, forex, and crypto",
                RateLimits = "Free: 5 calls/min, Basic: 100 calls/min",
                Notes = "Excellent data quality, recommended primary provider",
                Tips = "Free tier perfect for testing, paid plans for production"
            },
            new ApiProvider
            {
                Id = "finnhub",
                DisplayName = "Finnhub",
                Category = "Data",
                Icon = "📊",
                Pricing = "Freemium", 
                WebsiteUrl = "https://finnhub.io/register",
                KeyFields = new List<string> { "FINNHUB_API_KEY" },
                Description = "Stock market data, news, and earnings information",
                RateLimits = "Free: 60 calls/min",
                Notes = "Great for news integration and earnings data",
                Tips = "Register → Dashboard → API Key"
            },
            new ApiProvider
            {
                Id = "alphavantage",
                DisplayName = "Alpha Vantage",
                Category = "Data",
                Icon = "🔍",
                Pricing = "Freemium",
                WebsiteUrl = "https://www.alphavantage.co/support/#api-key",
                KeyFields = new List<string> { "ALPHAVANTAGE_API_KEY" },
                Description = "Stock, forex, and crypto data with fundamental analysis",
                RateLimits = "Free: 25 calls/day, Premium: 1200 calls/min",
                Notes = "Good for fundamental data and economic indicators",
                Tips = "Free tier limited but useful for basic analysis"
            },
            new ApiProvider
            {
                Id = "iex",
                DisplayName = "IEX Cloud",
                Category = "Data",
                Icon = "☁️",
                Pricing = "Freemium",
                WebsiteUrl = "https://iexcloud.io/console/tokens",
                KeyFields = new List<string> { "IEX_API_KEY" },
                Description = "Reliable market data with good free tier",
                RateLimits = "Free: 50K core calls/month",
                Notes = "Reliable and well-documented API",
                Tips = "Good backup data source"
            },

            // Paper Trading
            new ApiProvider
            {
                Id = "alpaca",
                DisplayName = "Alpaca Markets",
                Category = "Trading",
                Icon = "🦙",
                Pricing = "Free",
                WebsiteUrl = "https://app.alpaca.markets/paper/dashboard/overview",
                KeyFields = new List<string> { "ALPACA_API_KEY", "ALPACA_API_SECRET", "ALPACA_BASE_URL" },
                Description = "Commission-free trading with excellent paper trading platform",
                RateLimits = "200 requests/minute for trading",
                Notes = "Perfect for strategy testing and backtesting",
                Tips = "Paper trading is completely free - great for testing strategies"
            },

            // News Providers
            new ApiProvider
            {
                Id = "newsapi",
                DisplayName = "NewsAPI",
                Category = "News",
                Icon = "📰",
                Pricing = "Freemium",
                WebsiteUrl = "https://newsapi.org/register",
                KeyFields = new List<string> { "NEWSAPI_KEY" },
                Description = "Breaking news and headlines from around the world",
                RateLimits = "Free: 1000 calls/day",
                Notes = "Good for market sentiment analysis",
                Tips = "Free tier sufficient for most use cases"
            }
        };
    }

    public static List<ApiProvider> GetProvidersByCategory(string category)
    {
        return GetAllProviders().Where(p => p.Category.Equals(category, StringComparison.OrdinalIgnoreCase)).ToList();
    }

    public static ApiProvider? GetProvider(string id)
    {
        return GetAllProviders().FirstOrDefault(p => p.Id.Equals(id, StringComparison.OrdinalIgnoreCase));
    }
}