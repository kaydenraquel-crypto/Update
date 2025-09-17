using System;
using System.Collections.Generic;

namespace NovaSignalDesktop.Services;

public static class EnvVarInjector
{
    public static readonly (string ProviderId, string KeyName)[] KnownProviderKeys = new (string, string)[]
    {
        ("anthropic","CLAUDE_API_KEY"),
        ("openai","OPENAI_API_KEY"),
        ("groq","GROQ_API_KEY"),
        ("fingpt","FINGPT_API_KEY"),
        ("polygon","POLYGON_API_KEY"),
        ("finnhub","FINNHUB_API_KEY"),
        ("alphavantage","ALPHAVANTAGE_API_KEY"),
        ("tiingo","TIINGO_API_KEY"),
        ("iex","IEX_API_KEY"),
        ("twelvedata","TWELVEDATA_API_KEY"),
        ("fmp","FMP_API_KEY"),
        ("newsapi","NEWSAPI_KEY"),
        ("alpaca","ALPACA_API_KEY"), ("alpaca","ALPACA_API_SECRET"),
        ("binance","BINANCE_API_KEY"), ("binance","BINANCE_API_SECRET"),
        ("coinbase","COINBASE_API_KEY"), ("coinbase","COINBASE_API_SECRET"),
        ("kraken","KRAKEN_API_KEY"), ("kraken","KRAKEN_API_SECRET"),
        ("bybit","BYBIT_API_KEY"), ("bybit","BYBIT_API_SECRET"),
        ("okx","OKX_API_KEY"), ("okx","OKX_API_SECRET"),
        ("tradier","TRADIER_API_KEY"),
        ("tda","TDA_API_KEY"),
    };

    // Apply all known keys from the vault into process environment
    public static int ApplyAllToProcess(VaultStorage vault, IEnumerable<(string ProviderId, string KeyName)> keys)
    {
        int count = 0;
        foreach (var (provider, key) in keys)
        {
            if (vault.TryGet(provider, key, out var value) && !string.IsNullOrWhiteSpace(value))
            {
                Environment.SetEnvironmentVariable(key, value, EnvironmentVariableTarget.Process);
                count++;
            }
        }
        return count;
    }
}
