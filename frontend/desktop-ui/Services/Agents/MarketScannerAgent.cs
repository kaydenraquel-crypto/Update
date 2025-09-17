using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services.Agents;

public class TradingOpportunity
{
    public string Symbol { get; set; } = string.Empty;
    public string Signal { get; set; } = string.Empty;
    public string Pattern { get; set; } = string.Empty;
    public double Confidence { get; set; }
    public double Price { get; set; }
    public string Timeframe { get; set; } = string.Empty;
}

public class MarketScannerAgent : IAgent
{
    public string Id => "market-scanner";
    public string Name => "Market Opportunity Scanner";
    public string Description => "Scans market for trading opportunities using technical analysis patterns and momentum indicators";
    public AgentState State { get; private set; } = AgentState.Stopped;
    public string[] RequestedTokens => new[] { "market-data-read", "signals-write", "alerts-write" };

    public event Action<string>? Log;

    private CancellationTokenSource? _cts;
    private DateTime _lastScan = DateTime.MinValue;
    private readonly List<string> _scanUniverse = new() 
    { 
        "AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX", "ADBE", "CRM",
        "ORCL", "INTC", "AMD", "IBM", "UBER", "LYFT", "SHOP", "SQ", "PYPL", "SNAP"
    };

    public async Task<bool> StartAsync(CancellationToken ct = default)
    {
        if (State == AgentState.Running || State == AgentState.Starting) return true;
        
        _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        State = AgentState.Starting;
        Log?.Invoke("🔍 Market Scanner Agent starting...");
        
        _ = Task.Run(ScanMarketsAsync, _cts.Token);
        State = AgentState.Running;
        
        Log?.Invoke($"✅ Scanning {_scanUniverse.Count} symbols for trading opportunities");
        return true;
    }

    public Task StopAsync(CancellationToken ct = default)
    {
        try { _cts?.Cancel(); } catch { }
        State = AgentState.Stopped;
        Log?.Invoke("🛑 Market Scanner Agent stopped");
        return Task.CompletedTask;
    }

    private async Task ScanMarketsAsync()
    {
        try
        {
            while (!_cts?.Token.IsCancellationRequested == true)
            {
                if (DateTime.Now - _lastScan >= TimeSpan.FromMinutes(2))
                {
                    await PerformMarketScanAsync();
                    _lastScan = DateTime.Now;
                }
                
                await Task.Delay(TimeSpan.FromMinutes(1), _cts.Token);
            }
        }
        catch (OperationCanceledException)
        {
            Log?.Invoke("📊 Market scanning cancelled");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Market scan error: {ex.Message}");
            State = AgentState.Error;
        }
    }

    private async Task PerformMarketScanAsync()
    {
        try
        {
            Log?.Invoke("🔍 Scanning market for opportunities...");
            
            var opportunities = new List<TradingOpportunity>();
            
            foreach (var symbol in _scanUniverse)
            {
                var opportunity = await AnalyzeSymbolAsync(symbol);
                if (opportunity != null && opportunity.Confidence > 60)
                {
                    opportunities.Add(opportunity);
                }
                
                await Task.Delay(50, _cts.Token); // Rate limiting
            }
            
            // Sort by confidence and take top opportunities
            var topOpportunities = opportunities
                .OrderByDescending(o => o.Confidence)
                .Take(5)
                .ToList();
            
            if (topOpportunities.Any())
            {
                Log?.Invoke($"🎯 Found {topOpportunities.Count} high-confidence opportunities:");
                
                foreach (var opp in topOpportunities)
                {
                    var emoji = opp.Signal.Contains("BUY") ? "🟢" : "🔴";
                    Log?.Invoke($"{emoji} {opp.Symbol}: {opp.Signal} - {opp.Pattern} (Confidence: {opp.Confidence:F0}%)");
                }
            }
            else
            {
                Log?.Invoke("📊 No high-confidence opportunities found in current scan");
            }
            
            // Market condition summary
            var bullishCount = opportunities.Count(o => o.Signal.Contains("BUY"));
            var bearishCount = opportunities.Count(o => o.Signal.Contains("SELL"));
            var marketSentiment = GetMarketSentiment(bullishCount, bearishCount);
            
            Log?.Invoke($"📈 Market Conditions: {marketSentiment} ({bullishCount} bullish, {bearishCount} bearish signals)");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Scan failed: {ex.Message}");
        }
    }

    private async Task<TradingOpportunity?> AnalyzeSymbolAsync(string symbol)
    {
        try
        {
            // Simulate technical analysis (in real implementation, would use actual price data)
            var random = new Random();
            await Task.Delay(10); // Simulate analysis time
            
            // Generate realistic trading signals
            var patterns = new[]
            {
                "Breakout", "Golden Cross", "RSI Oversold", "RSI Overbought", 
                "Support Bounce", "Resistance Break", "Flag Pattern", "Cup & Handle",
                "Double Bottom", "Head & Shoulders", "Ascending Triangle", "Falling Wedge"
            };
            
            var signals = new[] { "BUY", "SELL", "STRONG BUY", "STRONG SELL" };
            
            // Only return signals with decent probability
            if (random.NextDouble() < 0.25) // 25% chance of finding a signal
            {
                var pattern = patterns[random.Next(patterns.Length)];
                var signal = signals[random.Next(signals.Length)];
                var confidence = 60 + random.NextDouble() * 35; // 60-95% confidence
                var price = 100 + random.NextDouble() * 300; // Simulated price
                
                // Adjust confidence based on pattern type
                confidence += pattern switch
                {
                    "Golden Cross" or "Cup & Handle" => 10,
                    "Breakout" or "Support Bounce" => 5,
                    "Head & Shoulders" => -5,
                    _ => 0
                };
                
                return new TradingOpportunity
                {
                    Symbol = symbol,
                    Signal = signal,
                    Pattern = pattern,
                    Confidence = Math.Min(95, confidence),
                    Price = price,
                    Timeframe = GetRandomTimeframe(random)
                };
            }
            
            return null;
        }
        catch
        {
            return null;
        }
    }

    private string GetRandomTimeframe(Random random)
    {
        var timeframes = new[] { "5m", "15m", "1h", "4h", "1d" };
        return timeframes[random.Next(timeframes.Length)];
    }

    private string GetMarketSentiment(int bullishCount, int bearishCount)
    {
        var ratio = bullishCount + bearishCount == 0 ? 0.5 : (double)bullishCount / (bullishCount + bearishCount);
        
        return ratio switch
        {
            > 0.7 => "🚀 Strong Bullish",
            > 0.6 => "📈 Bullish",
            > 0.4 => "😐 Mixed/Neutral",
            > 0.3 => "📉 Bearish",
            _ => "💀 Strong Bearish"
        };
    }
}