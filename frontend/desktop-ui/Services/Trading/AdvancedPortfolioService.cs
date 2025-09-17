using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.ComponentModel;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignalDesktop.Models.Trading;

namespace NovaSignalDesktop.Services.Trading;

/// <summary>
/// Advanced portfolio management service with multi-account support
/// </summary>
public class AdvancedPortfolioService : INotifyPropertyChanged
{
    private readonly ConcurrentDictionary<string, AdvancedPortfolio> _portfolios = new();
    private readonly ConcurrentDictionary<string, PerformanceAnalytics> _analytics = new();
    private readonly Timer _updateTimer;
    private readonly Timer _analyticsTimer;
    private readonly IRealTimeDataService _dataService;
    private readonly IRiskManagementService _riskService;

    public event PropertyChangedEventHandler? PropertyChanged;
    public event Action<AdvancedPortfolio>? PortfolioUpdated;
    public event Action<PerformanceAnalytics>? AnalyticsUpdated;
    public event Action<string, string>? AlertGenerated; // AccountId, Message

    private bool _isRunning;
    public bool IsRunning
    {
        get => _isRunning;
        private set
        {
            _isRunning = value;
            OnPropertyChanged(nameof(IsRunning));
        }
    }

    public IReadOnlyDictionary<string, AdvancedPortfolio> Portfolios => _portfolios;
    public IReadOnlyDictionary<string, PerformanceAnalytics> Analytics => _analytics;

    public AdvancedPortfolioService(IRealTimeDataService dataService, IRiskManagementService riskService)
    {
        _dataService = dataService;
        _riskService = riskService;

        // Update portfolio values every 30 seconds
        _updateTimer = new Timer(UpdatePortfolios, null, Timeout.Infinite, Timeout.Infinite);

        // Calculate analytics every 5 minutes
        _analyticsTimer = new Timer(CalculateAnalytics, null, Timeout.Infinite, Timeout.Infinite);
    }

    /// <summary>
    /// Start portfolio monitoring
    /// </summary>
    public async Task StartAsync()
    {
        if (IsRunning) return;

        await InitializePortfoliosAsync();

        _updateTimer.Change(TimeSpan.Zero, TimeSpan.FromSeconds(30));
        _analyticsTimer.Change(TimeSpan.Zero, TimeSpan.FromMinutes(5));

        IsRunning = true;
    }

    /// <summary>
    /// Stop portfolio monitoring
    /// </summary>
    public Task StopAsync()
    {
        _updateTimer.Change(Timeout.Infinite, Timeout.Infinite);
        _analyticsTimer.Change(Timeout.Infinite, Timeout.Infinite);
        IsRunning = false;
        return Task.CompletedTask;
    }

    /// <summary>
    /// Initialize demo portfolios
    /// </summary>
    private async Task InitializePortfoliosAsync()
    {
        // Create demo portfolios
        var mainPortfolio = new AdvancedPortfolio
        {
            AccountId = "MAIN_001",
            AccountName = "Main Trading Account",
            AccountType = AccountType.Margin,
            CashBalance = 50000,
            BuyingPower = 100000
        };

        var iraPortfolio = new AdvancedPortfolio
        {
            AccountId = "IRA_001",
            AccountName = "Traditional IRA",
            AccountType = AccountType.IRA,
            CashBalance = 25000,
            BuyingPower = 25000
        };

        // Add positions to main portfolio
        mainPortfolio.Positions.AddRange(new[]
        {
            new AdvancedPosition
            {
                Symbol = "AAPL",
                Name = "Apple Inc.",
                Sector = "Technology",
                AssetType = AssetType.Stock,
                Shares = 100,
                AvgCost = 175.50,
                CurrentPrice = 182.30,
                Beta = 1.25,
                Volatility = 0.28,
                AcquiredDate = DateTime.Now.AddDays(-30)
            },
            new AdvancedPosition
            {
                Symbol = "MSFT",
                Name = "Microsoft Corporation",
                Sector = "Technology",
                AssetType = AssetType.Stock,
                Shares = 75,
                AvgCost = 340.00,
                CurrentPrice = 352.80,
                Beta = 1.15,
                Volatility = 0.25,
                AcquiredDate = DateTime.Now.AddDays(-45)
            },
            new AdvancedPosition
            {
                Symbol = "GOOGL",
                Name = "Alphabet Inc.",
                Sector = "Technology",
                AssetType = AssetType.Stock,
                Shares = 50,
                AvgCost = 135.20,
                CurrentPrice = 142.75,
                Beta = 1.35,
                Volatility = 0.32,
                AcquiredDate = DateTime.Now.AddDays(-20)
            },
            new AdvancedPosition
            {
                Symbol = "SPY",
                Name = "SPDR S&P 500 ETF",
                Sector = "ETF",
                AssetType = AssetType.ETF,
                Shares = 200,
                AvgCost = 420.50,
                CurrentPrice = 435.20,
                Beta = 1.00,
                Volatility = 0.18,
                AcquiredDate = DateTime.Now.AddDays(-60)
            },
            new AdvancedPosition
            {
                Symbol = "TSLA",
                Name = "Tesla Inc.",
                Sector = "Consumer Discretionary",
                AssetType = AssetType.Stock,
                Shares = 40,
                AvgCost = 245.80,
                CurrentPrice = 268.90,
                Beta = 1.85,
                Volatility = 0.55,
                AcquiredDate = DateTime.Now.AddDays(-15)
            }
        });

        // Add positions to IRA portfolio
        iraPortfolio.Positions.AddRange(new[]
        {
            new AdvancedPosition
            {
                Symbol = "VTI",
                Name = "Vanguard Total Stock Market ETF",
                Sector = "ETF",
                AssetType = AssetType.ETF,
                Shares = 300,
                AvgCost = 220.00,
                CurrentPrice = 235.80,
                Beta = 1.02,
                Volatility = 0.19,
                AcquiredDate = DateTime.Now.AddDays(-90)
            },
            new AdvancedPosition
            {
                Symbol = "BND",
                Name = "Vanguard Total Bond Market ETF",
                Sector = "Fixed Income",
                AssetType = AssetType.ETF,
                Shares = 150,
                AvgCost = 78.50,
                CurrentPrice = 76.20,
                Beta = 0.15,
                Volatility = 0.08,
                AcquiredDate = DateTime.Now.AddDays(-120)
            }
        });

        _portfolios[mainPortfolio.AccountId] = mainPortfolio;
        _portfolios[iraPortfolio.AccountId] = iraPortfolio;

        // Initial calculation
        foreach (var portfolio in _portfolios.Values)
        {
            await UpdatePortfolioMetrics(portfolio);
        }
    }

    /// <summary>
    /// Update all portfolios with current market data
    /// </summary>
    private async void UpdatePortfolios(object? state)
    {
        try
        {
            var tasks = _portfolios.Values.Select(UpdatePortfolioMetrics);
            await Task.WhenAll(tasks);
        }
        catch (Exception ex)
        {
            AlertGenerated?.Invoke("SYSTEM", $"Portfolio update error: {ex.Message}");
        }
    }

    /// <summary>
    /// Update individual portfolio metrics
    /// </summary>
    private async Task UpdatePortfolioMetrics(AdvancedPortfolio portfolio)
    {
        // Simulate real-time price updates
        var random = new Random();
        var totalValue = 0.0;

        foreach (var position in portfolio.Positions)
        {
            // Simulate price movement based on volatility
            var priceChange = (random.NextDouble() - 0.5) * 2 * position.Volatility * 0.1;
            position.CurrentPrice *= (1 + priceChange);

            // Calculate day change (simulated)
            var dayChange = position.CurrentPrice * ((random.NextDouble() - 0.5) * 0.04);
            position.DayChange = dayChange;
            position.DayChangePercent = (dayChange / position.CurrentPrice) * 100;

            totalValue += position.MarketValue;
        }

        // Update portfolio totals
        portfolio.TotalValue = totalValue + portfolio.CashBalance;
        portfolio.TotalCost = portfolio.Positions.Sum(p => p.TotalCost) + portfolio.CashBalance;

        // Calculate day change
        var portfolioDayChange = portfolio.Positions.Sum(p => p.DayChange);
        portfolio.DayChange = portfolioDayChange;
        portfolio.DayChangePercent = portfolio.TotalValue > 0 ? (portfolioDayChange / portfolio.TotalValue) * 100 : 0;

        // Calculate metrics
        portfolio.CalculateMetrics();

        // Check risk limits
        await _riskService.EvaluatePortfolioRisk(portfolio);

        // Add performance snapshot
        portfolio.PerformanceHistory.Add(new PortfolioSnapshot
        {
            Timestamp = DateTime.Now,
            TotalValue = portfolio.TotalValue,
            TotalPnL = portfolio.TotalPnL,
            DayChange = portfolio.DayChange,
            Beta = portfolio.PortfolioBeta,
            Volatility = portfolio.PortfolioVolatility,
            SectorWeights = new Dictionary<string, double>(portfolio.SectorAllocation)
        });

        // Keep only last 1000 snapshots
        if (portfolio.PerformanceHistory.Count > 1000)
        {
            portfolio.PerformanceHistory.RemoveAt(0);
        }

        PortfolioUpdated?.Invoke(portfolio);

        // Generate alerts for significant changes
        if (Math.Abs(portfolio.DayChangePercent) > 5)
        {
            var direction = portfolio.DayChangePercent > 0 ? "up" : "down";
            AlertGenerated?.Invoke(portfolio.AccountId,
                $"Portfolio {direction} {Math.Abs(portfolio.DayChangePercent):F1}% today");
        }
    }

    /// <summary>
    /// Calculate advanced performance analytics
    /// </summary>
    private async void CalculateAnalytics(object? state)
    {
        try
        {
            var tasks = _portfolios.Keys.Select(CalculatePortfolioAnalytics);
            await Task.WhenAll(tasks);
        }
        catch (Exception ex)
        {
            AlertGenerated?.Invoke("SYSTEM", $"Analytics calculation error: {ex.Message}");
        }
    }

    /// <summary>
    /// Calculate analytics for a specific portfolio
    /// </summary>
    private async Task CalculatePortfolioAnalytics(string accountId)
    {
        if (!_portfolios.TryGetValue(accountId, out var portfolio)) return;

        var analytics = new PerformanceAnalytics
        {
            CalculatedDate = DateTime.Now
        };

        // Get performance history
        var history = portfolio.PerformanceHistory.OrderBy(h => h.Timestamp).ToList();
        if (history.Count < 2) return;

        // Calculate returns
        var returns = new List<double>();
        for (int i = 1; i < history.Count; i++)
        {
            var dailyReturn = (history[i].TotalValue - history[i-1].TotalValue) / history[i-1].TotalValue;
            returns.Add(dailyReturn);
        }

        if (!returns.Any()) return;

        // Basic return metrics
        analytics.TotalReturn = portfolio.TotalPnLPercent;
        analytics.AnnualizedReturn = CalculateAnnualizedReturn(returns);

        // Risk metrics
        analytics.StandardDeviation = CalculateStandardDeviation(returns);
        analytics.DownsideDeviation = CalculateDownsideDeviation(returns);
        analytics.SharpeRatio = CalculateSharpeRatio(analytics.AnnualizedReturn, analytics.StandardDeviation);
        analytics.SortinoRatio = CalculateSortinoRatio(analytics.AnnualizedReturn, analytics.DownsideDeviation);

        // Drawdown analysis
        var drawdowns = CalculateDrawdowns(history);
        analytics.MaxDrawdown = drawdowns.Any() ? drawdowns.Max() : 0;
        analytics.CurrentDrawdown = drawdowns.LastOrDefault();

        // Win/Loss statistics (simplified - would need trade data)
        analytics.TotalTrades = portfolio.Positions.Count;
        analytics.WinningTrades = portfolio.Positions.Count(p => p.UnrealizedPnL > 0);
        analytics.LosingTrades = portfolio.Positions.Count(p => p.UnrealizedPnL < 0);
        analytics.AvgWin = portfolio.Positions.Where(p => p.UnrealizedPnL > 0).DefaultIfEmpty().Average(p => p?.UnrealizedPnL ?? 0);
        analytics.AvgLoss = portfolio.Positions.Where(p => p.UnrealizedPnL < 0).DefaultIfEmpty().Average(p => p?.UnrealizedPnL ?? 0);

        // Time-based returns
        if (history.Count >= 1) analytics.DayReturn = returns.LastOrDefault() * 100;
        if (history.Count >= 7) analytics.WeekReturn = CalculatePeriodReturn(history, 7);
        if (history.Count >= 30) analytics.MonthReturn = CalculatePeriodReturn(history, 30);
        if (history.Count >= 90) analytics.QuarterReturn = CalculatePeriodReturn(history, 90);
        if (history.Count >= 252) analytics.YearReturn = CalculatePeriodReturn(history, 252);

        analytics.InceptionReturn = portfolio.TotalPnLPercent;

        // Risk-adjusted metrics
        analytics.CalmarRatio = analytics.MaxDrawdown != 0 ? analytics.AnnualizedReturn / Math.Abs(analytics.MaxDrawdown) : 0;

        _analytics[accountId] = analytics;
        AnalyticsUpdated?.Invoke(analytics);

        await Task.CompletedTask;
    }

    /// <summary>
    /// Add new position to portfolio
    /// </summary>
    public async Task AddPositionAsync(string accountId, AdvancedPosition position)
    {
        if (!_portfolios.TryGetValue(accountId, out var portfolio)) return;

        var existingPosition = portfolio.Positions.FirstOrDefault(p => p.Symbol == position.Symbol);
        if (existingPosition != null)
        {
            // Average down/up
            var totalShares = existingPosition.Shares + position.Shares;
            var totalCost = (existingPosition.Shares * existingPosition.AvgCost) + (position.Shares * position.AvgCost);
            existingPosition.Shares = totalShares;
            existingPosition.AvgCost = totalCost / totalShares;
        }
        else
        {
            portfolio.Positions.Add(position);
        }

        await UpdatePortfolioMetrics(portfolio);
    }

    /// <summary>
    /// Remove or reduce position
    /// </summary>
    public async Task RemovePositionAsync(string accountId, string symbol, double shares)
    {
        if (!_portfolios.TryGetValue(accountId, out var portfolio)) return;

        var position = portfolio.Positions.FirstOrDefault(p => p.Symbol == symbol);
        if (position == null) return;

        position.Shares -= shares;
        if (position.Shares <= 0)
        {
            portfolio.Positions.Remove(position);
        }

        await UpdatePortfolioMetrics(portfolio);
    }

    /// <summary>
    /// Get portfolio by account ID
    /// </summary>
    public AdvancedPortfolio? GetPortfolio(string accountId)
    {
        return _portfolios.TryGetValue(accountId, out var portfolio) ? portfolio : null;
    }

    /// <summary>
    /// Get analytics for account
    /// </summary>
    public PerformanceAnalytics? GetAnalytics(string accountId)
    {
        return _analytics.TryGetValue(accountId, out var analytics) ? analytics : null;
    }

    /// <summary>
    /// Calculate annualized return from daily returns
    /// </summary>
    private double CalculateAnnualizedReturn(List<double> returns)
    {
        if (!returns.Any()) return 0;

        var compoundReturn = returns.Aggregate(1.0, (acc, r) => acc * (1 + r));
        var periodsPerYear = 252.0; // Trading days
        var years = returns.Count / periodsPerYear;

        return years > 0 ? (Math.Pow(compoundReturn, 1.0 / years) - 1) * 100 : 0;
    }

    /// <summary>
    /// Calculate standard deviation of returns
    /// </summary>
    private double CalculateStandardDeviation(List<double> returns)
    {
        if (returns.Count < 2) return 0;

        var mean = returns.Average();
        var variance = returns.Sum(r => Math.Pow(r - mean, 2)) / (returns.Count - 1);
        return Math.Sqrt(variance) * Math.Sqrt(252) * 100; // Annualized
    }

    /// <summary>
    /// Calculate downside deviation
    /// </summary>
    private double CalculateDownsideDeviation(List<double> returns)
    {
        var negativeReturns = returns.Where(r => r < 0).ToList();
        if (!negativeReturns.Any()) return 0;

        var mean = negativeReturns.Average();
        var variance = negativeReturns.Sum(r => Math.Pow(r - mean, 2)) / negativeReturns.Count;
        return Math.Sqrt(variance) * Math.Sqrt(252) * 100; // Annualized
    }

    /// <summary>
    /// Calculate Sharpe ratio
    /// </summary>
    private double CalculateSharpeRatio(double annualReturn, double volatility)
    {
        var riskFreeRate = 2.0; // Assume 2% risk-free rate
        return volatility > 0 ? (annualReturn - riskFreeRate) / volatility : 0;
    }

    /// <summary>
    /// Calculate Sortino ratio
    /// </summary>
    private double CalculateSortinoRatio(double annualReturn, double downsideDeviation)
    {
        var riskFreeRate = 2.0; // Assume 2% risk-free rate
        return downsideDeviation > 0 ? (annualReturn - riskFreeRate) / downsideDeviation : 0;
    }

    /// <summary>
    /// Calculate drawdowns from performance history
    /// </summary>
    private List<double> CalculateDrawdowns(List<PortfolioSnapshot> history)
    {
        var drawdowns = new List<double>();
        var peak = history.First().TotalValue;

        foreach (var snapshot in history)
        {
            if (snapshot.TotalValue > peak)
                peak = snapshot.TotalValue;

            var drawdown = (snapshot.TotalValue - peak) / peak * 100;
            drawdowns.Add(drawdown);
        }

        return drawdowns;
    }

    /// <summary>
    /// Calculate return for specific period
    /// </summary>
    private double CalculatePeriodReturn(List<PortfolioSnapshot> history, int days)
    {
        if (history.Count < days) return 0;

        var startValue = history[^days].TotalValue;
        var endValue = history.Last().TotalValue;

        return ((endValue - startValue) / startValue) * 100;
    }

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    public void Dispose()
    {
        _updateTimer?.Dispose();
        _analyticsTimer?.Dispose();
    }
}

/// <summary>
/// Interface for real-time market data service
/// </summary>
public interface IRealTimeDataService
{
    Task<MarketDataSnapshot?> GetQuoteAsync(string symbol);
    Task<Dictionary<string, MarketDataSnapshot>> GetQuotesAsync(IEnumerable<string> symbols);
    event Action<MarketDataSnapshot> QuoteUpdated;
}

/// <summary>
/// Interface for risk management service
/// </summary>
public interface IRiskManagementService
{
    Task EvaluatePortfolioRisk(AdvancedPortfolio portfolio);
    Task<List<RiskViolation>> CheckRiskLimits(AdvancedPortfolio portfolio);
    event Action<RiskAlert> RiskAlertGenerated;
}