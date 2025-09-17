using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services.Agents;

public class PortfolioPosition
{
    public string Symbol { get; set; } = string.Empty;
    public double Shares { get; set; }
    public double AvgCost { get; set; }
    public double CurrentPrice { get; set; }
    public double MarketValue => Shares * CurrentPrice;
    public double UnrealizedPnL => MarketValue - (Shares * AvgCost);
    public double PnLPercent => (UnrealizedPnL / (Shares * AvgCost)) * 100;
}

public class PortfolioSummary
{
    public double TotalValue { get; set; }
    public double TotalCost { get; set; }
    public double TotalPnL { get; set; }
    public double TotalPnLPercent { get; set; }
    public double DayChange { get; set; }
    public double DayChangePercent { get; set; }
    public List<PortfolioPosition> Positions { get; set; } = new();
    public DateTime LastUpdated { get; set; }
}

public class PortfolioManagerAgent : IAgent
{
    public string Id => "portfolio-manager";
    public string Name => "Portfolio Manager";
    public string Description => "Manages portfolio positions, tracks P&L, and provides performance analytics";
    public AgentState State { get; private set; } = AgentState.Stopped;
    public string[] RequestedTokens => new[] { "portfolio-read", "portfolio-write", "market-data-read" };

    public event Action<string>? Log;
    public event Action<PortfolioSummary>? OnPortfolioUpdate;

    private CancellationTokenSource? _cts;
    private DateTime _lastUpdate = DateTime.MinValue;
    private readonly Dictionary<string, PortfolioPosition> _positions = new();
    private PortfolioSummary _lastSummary = new();

    public async Task<bool> StartAsync(CancellationToken ct = default)
    {
        if (State == AgentState.Running || State == AgentState.Starting) return true;
        
        _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        State = AgentState.Starting;
        Log?.Invoke("💼 Portfolio Manager Agent starting...");
        
        await InitializePortfolioAsync();
        _ = Task.Run(ManagePortfolioAsync, _cts.Token);
        State = AgentState.Running;
        
        Log?.Invoke("✅ Portfolio management active - tracking positions and P&L");
        return true;
    }

    public Task StopAsync(CancellationToken ct = default)
    {
        try { _cts?.Cancel(); } catch { }
        State = AgentState.Stopped;
        Log?.Invoke("🛑 Portfolio Manager Agent stopped");
        return Task.CompletedTask;
    }

    private async Task InitializePortfolioAsync()
    {
        // Initialize with some demo positions
        _positions["AAPL"] = new PortfolioPosition 
        { 
            Symbol = "AAPL", 
            Shares = 50, 
            AvgCost = 165.0, 
            CurrentPrice = 175.0 
        };
        
        _positions["MSFT"] = new PortfolioPosition 
        { 
            Symbol = "MSFT", 
            Shares = 30, 
            AvgCost = 370.0, 
            CurrentPrice = 380.0 
        };
        
        _positions["GOOGL"] = new PortfolioPosition 
        { 
            Symbol = "GOOGL", 
            Shares = 25, 
            AvgCost = 135.0, 
            CurrentPrice = 140.0 
        };
        
        _positions["TSLA"] = new PortfolioPosition 
        { 
            Symbol = "TSLA", 
            Shares = 20, 
            AvgCost = 240.0, 
            CurrentPrice = 250.0 
        };
        
        await Task.Delay(50);
        Log?.Invoke($"📊 Initialized portfolio with {_positions.Count} positions");
    }

    private async Task ManagePortfolioAsync()
    {
        try
        {
            while (!_cts?.Token.IsCancellationRequested == true)
            {
                if (DateTime.Now - _lastUpdate >= TimeSpan.FromMinutes(2))
                {
                    await UpdatePortfolioAsync();
                    _lastUpdate = DateTime.Now;
                }
                
                await Task.Delay(TimeSpan.FromMinutes(1), _cts.Token);
            }
        }
        catch (OperationCanceledException)
        {
            Log?.Invoke("💼 Portfolio management cancelled");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Portfolio management error: {ex.Message}");
            State = AgentState.Error;
        }
    }

    private async Task UpdatePortfolioAsync()
    {
        try
        {
            Log?.Invoke("📊 Updating portfolio positions...");
            
            // Simulate price updates
            await UpdatePositionPricesAsync();
            
            // Calculate portfolio summary
            var summary = CalculatePortfolioSummary();
            _lastSummary = summary;
            
            // Log portfolio performance
            LogPortfolioPerformance(summary);
            
            OnPortfolioUpdate?.Invoke(summary);
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Portfolio update failed: {ex.Message}");
        }
    }

    private async Task UpdatePositionPricesAsync()
    {
        var random = new Random();
        
        foreach (var position in _positions.Values)
        {
            // Simulate realistic price movements
            var volatility = GetVolatilityForSymbol(position.Symbol);
            var change = (random.NextDouble() - 0.5) * 2 * volatility;
            position.CurrentPrice *= (1 + change);
            
            await Task.Delay(25, _cts.Token);
        }
    }

    private PortfolioSummary CalculatePortfolioSummary()
    {
        var positions = _positions.Values.ToList();
        var totalValue = positions.Sum(p => p.MarketValue);
        var totalCost = positions.Sum(p => p.Shares * p.AvgCost);
        var totalPnL = totalValue - totalCost;
        var totalPnLPercent = (totalPnL / totalCost) * 100;
        
        // Simulate day change (would be calculated from yesterday's close in real implementation)
        var random = new Random();
        var dayChange = totalValue * ((random.NextDouble() - 0.5) * 0.04); // ±2% day change
        var dayChangePercent = (dayChange / totalValue) * 100;
        
        return new PortfolioSummary
        {
            TotalValue = totalValue,
            TotalCost = totalCost,
            TotalPnL = totalPnL,
            TotalPnLPercent = totalPnLPercent,
            DayChange = dayChange,
            DayChangePercent = dayChangePercent,
            Positions = positions,
            LastUpdated = DateTime.Now
        };
    }

    private void LogPortfolioPerformance(PortfolioSummary summary)
    {
        var pnlEmoji = summary.TotalPnL >= 0 ? "📈" : "📉";
        var dayEmoji = summary.DayChange >= 0 ? "🟢" : "🔴";
        
        Log?.Invoke($"{pnlEmoji} Portfolio Value: ${summary.TotalValue:F2}");
        Log?.Invoke($"   • Total P&L: ${summary.TotalPnL:F2} ({summary.TotalPnLPercent:F1}%)");
        Log?.Invoke($"{dayEmoji} Day Change: ${summary.DayChange:F2} ({summary.DayChangePercent:F1}%)");
        
        // Show top gainers and losers
        var sortedPositions = summary.Positions.OrderByDescending(p => p.PnLPercent).ToList();
        
        if (sortedPositions.Any())
        {
            var topGainer = sortedPositions.First();
            var topLoser = sortedPositions.Last();
            
            if (topGainer.PnLPercent > 0)
                Log?.Invoke($"🏆 Top Gainer: {topGainer.Symbol} (+{topGainer.PnLPercent:F1}%)");
                
            if (topLoser.PnLPercent < 0)
                Log?.Invoke($"📉 Top Loser: {topLoser.Symbol} ({topLoser.PnLPercent:F1}%)");
        }
        
        // Risk alerts
        CheckRiskAlerts(summary);
    }

    private void CheckRiskAlerts(PortfolioSummary summary)
    {
        // Check for large position losses
        foreach (var position in summary.Positions)
        {
            if (position.PnLPercent < -10)
                Log?.Invoke($"⚠️ RISK ALERT: {position.Symbol} down {Math.Abs(position.PnLPercent):F1}%");
        }
        
        // Check for overall portfolio loss
        if (summary.TotalPnLPercent < -5)
            Log?.Invoke($"🚨 PORTFOLIO ALERT: Total loss exceeds 5% ({summary.TotalPnLPercent:F1}%)");
            
        // Check for concentration risk
        var maxPositionPercent = summary.Positions.Max(p => (p.MarketValue / summary.TotalValue) * 100);
        if (maxPositionPercent > 40)
            Log?.Invoke($"⚠️ CONCENTRATION RISK: Single position exceeds 40% of portfolio");
    }

    private double GetVolatilityForSymbol(string symbol)
    {
        return symbol switch
        {
            "TSLA" => 0.003, // Higher volatility
            "AAPL" => 0.0015,
            "MSFT" => 0.0015,
            "GOOGL" => 0.002,
            _ => 0.002
        };
    }

    public PortfolioSummary GetCurrentPortfolio() => _lastSummary;
    
    public void AddPosition(string symbol, double shares, double avgCost)
    {
        if (_positions.ContainsKey(symbol))
        {
            var existing = _positions[symbol];
            var totalShares = existing.Shares + shares;
            var totalCost = (existing.Shares * existing.AvgCost) + (shares * avgCost);
            existing.Shares = totalShares;
            existing.AvgCost = totalCost / totalShares;
        }
        else
        {
            _positions[symbol] = new PortfolioPosition
            {
                Symbol = symbol,
                Shares = shares,
                AvgCost = avgCost,
                CurrentPrice = avgCost // Will be updated with real price
            };
        }
        
        Log?.Invoke($"📊 Added position: {shares} shares of {symbol} at ${avgCost:F2}");
    }
    
    public void RemovePosition(string symbol, double shares)
    {
        if (_positions.ContainsKey(symbol))
        {
            var position = _positions[symbol];
            position.Shares -= shares;
            
            if (position.Shares <= 0)
            {
                _positions.Remove(symbol);
                Log?.Invoke($"📊 Closed position: {symbol}");
            }
            else
            {
                Log?.Invoke($"📊 Reduced position: {symbol} by {shares} shares");
            }
        }
    }
}