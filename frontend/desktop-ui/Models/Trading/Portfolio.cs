using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Linq;

namespace NovaSignalDesktop.Models.Trading;

/// <summary>
/// Advanced portfolio position with comprehensive analytics
/// </summary>
public class AdvancedPosition : INotifyPropertyChanged
{
    private double _currentPrice;
    private double _dayChange;
    private double _dayChangePercent;

    public string Symbol { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string Sector { get; set; } = string.Empty;
    public AssetType AssetType { get; set; }

    // Position Details
    public double Shares { get; set; }
    public double AvgCost { get; set; }
    public double CurrentPrice
    {
        get => _currentPrice;
        set
        {
            _currentPrice = value;
            OnPropertyChanged(nameof(CurrentPrice));
            OnPropertyChanged(nameof(MarketValue));
            OnPropertyChanged(nameof(UnrealizedPnL));
            OnPropertyChanged(nameof(PnLPercent));
        }
    }

    // Price Movement
    public double DayChange
    {
        get => _dayChange;
        set
        {
            _dayChange = value;
            OnPropertyChanged(nameof(DayChange));
        }
    }

    public double DayChangePercent
    {
        get => _dayChangePercent;
        set
        {
            _dayChangePercent = value;
            OnPropertyChanged(nameof(DayChangePercent));
        }
    }

    // Calculated Properties
    public double MarketValue => Shares * CurrentPrice;
    public double TotalCost => Shares * AvgCost;
    public double UnrealizedPnL => MarketValue - TotalCost;
    public double PnLPercent => TotalCost > 0 ? (UnrealizedPnL / TotalCost) * 100 : 0;
    public double PortfolioWeight { get; set; }

    // Risk Metrics
    public double Beta { get; set; }
    public double Volatility { get; set; }
    public double VaR { get; set; } // Value at Risk (1 day, 95% confidence)

    // Additional Metrics
    public double Volume { get; set; }
    public double AvgVolume { get; set; }
    public double MarketCap { get; set; }
    public double PE { get; set; }
    public double DividendYield { get; set; }

    public DateTime LastUpdated { get; set; }
    public DateTime AcquiredDate { get; set; }

    public event PropertyChangedEventHandler? PropertyChanged;

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }
}

/// <summary>
/// Multi-account portfolio with advanced analytics
/// </summary>
public class AdvancedPortfolio : INotifyPropertyChanged
{
    private double _totalValue;
    private double _dayChange;
    private double _dayChangePercent;

    public string AccountId { get; set; } = string.Empty;
    public string AccountName { get; set; } = string.Empty;
    public AccountType AccountType { get; set; }

    // Portfolio Summary
    public double TotalValue
    {
        get => _totalValue;
        set
        {
            _totalValue = value;
            OnPropertyChanged(nameof(TotalValue));
        }
    }

    public double TotalCost { get; set; }
    public double CashBalance { get; set; }
    public double BuyingPower { get; set; }
    public double MarginUsed { get; set; }

    // Performance Metrics
    public double TotalPnL => TotalValue - TotalCost;
    public double TotalPnLPercent => TotalCost > 0 ? (TotalPnL / TotalCost) * 100 : 0;

    public double DayChange
    {
        get => _dayChange;
        set
        {
            _dayChange = value;
            OnPropertyChanged(nameof(DayChange));
        }
    }

    public double DayChangePercent
    {
        get => _dayChangePercent;
        set
        {
            _dayChangePercent = value;
            OnPropertyChanged(nameof(DayChangePercent));
        }
    }

    // Risk Metrics
    public double PortfolioBeta { get; set; }
    public double PortfolioVolatility { get; set; }
    public double SharpeRatio { get; set; }
    public double MaxDrawdown { get; set; }
    public double VaR { get; set; } // Portfolio Value at Risk
    public double CVaR { get; set; } // Conditional Value at Risk

    // Performance Attribution
    public double AssetAllocationReturn { get; set; }
    public double SecuritySelectionReturn { get; set; }
    public double InteractionReturn { get; set; }

    // Positions
    public List<AdvancedPosition> Positions { get; set; } = new();
    public Dictionary<string, double> SectorAllocation { get; set; } = new();
    public Dictionary<AssetType, double> AssetAllocation { get; set; } = new();

    // Time Series Data
    public List<PortfolioSnapshot> PerformanceHistory { get; set; } = new();

    public DateTime LastUpdated { get; set; }

    public event PropertyChangedEventHandler? PropertyChanged;

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    /// <summary>
    /// Calculate portfolio metrics
    /// </summary>
    public void CalculateMetrics()
    {
        if (!Positions.Any()) return;

        // Update position weights
        foreach (var position in Positions)
        {
            position.PortfolioWeight = TotalValue > 0 ? (position.MarketValue / TotalValue) * 100 : 0;
        }

        // Calculate sector allocation
        SectorAllocation.Clear();
        foreach (var group in Positions.GroupBy(p => p.Sector))
        {
            var sectorValue = group.Sum(p => p.MarketValue);
            SectorAllocation[group.Key] = TotalValue > 0 ? (sectorValue / TotalValue) * 100 : 0;
        }

        // Calculate asset allocation
        AssetAllocation.Clear();
        foreach (var group in Positions.GroupBy(p => p.AssetType))
        {
            var assetValue = group.Sum(p => p.MarketValue);
            AssetAllocation[group.Key] = TotalValue > 0 ? (assetValue / TotalValue) * 100 : 0;
        }

        // Calculate portfolio beta (weighted average)
        PortfolioBeta = Positions.Sum(p => p.Beta * (p.PortfolioWeight / 100));

        // Calculate portfolio volatility (simplified)
        PortfolioVolatility = Math.Sqrt(Positions.Sum(p => Math.Pow(p.Volatility * (p.PortfolioWeight / 100), 2)));

        LastUpdated = DateTime.Now;
        OnPropertyChanged(nameof(TotalPnL));
        OnPropertyChanged(nameof(TotalPnLPercent));
    }
}

/// <summary>
/// Portfolio snapshot for historical tracking
/// </summary>
public class PortfolioSnapshot
{
    public DateTime Timestamp { get; set; }
    public double TotalValue { get; set; }
    public double TotalPnL { get; set; }
    public double DayChange { get; set; }
    public double Beta { get; set; }
    public double Volatility { get; set; }
    public double SharpeRatio { get; set; }
    public Dictionary<string, double> SectorWeights { get; set; } = new();
}

/// <summary>
/// Performance analytics for advanced reporting
/// </summary>
public class PerformanceAnalytics
{
    // Returns
    public double TotalReturn { get; set; }
    public double AnnualizedReturn { get; set; }
    public double BenchmarkReturn { get; set; }
    public double ExcessReturn { get; set; }
    public double AlphaReturn { get; set; }

    // Risk Metrics
    public double StandardDeviation { get; set; }
    public double DownsideDeviation { get; set; }
    public double SharpeRatio { get; set; }
    public double SortinoRatio { get; set; }
    public double InformationRatio { get; set; }
    public double TreynorRatio { get; set; }

    // Drawdown Analysis
    public double MaxDrawdown { get; set; }
    public DateTime MaxDrawdownStart { get; set; }
    public DateTime MaxDrawdownEnd { get; set; }
    public int MaxDrawdownDays { get; set; }
    public double CurrentDrawdown { get; set; }

    // Win/Loss Statistics
    public int TotalTrades { get; set; }
    public int WinningTrades { get; set; }
    public int LosingTrades { get; set; }
    public double WinRate => TotalTrades > 0 ? (double)WinningTrades / TotalTrades * 100 : 0;
    public double AvgWin { get; set; }
    public double AvgLoss { get; set; }
    public double ProfitFactor => Math.Abs(AvgLoss) > 0 ? AvgWin / Math.Abs(AvgLoss) : 0;

    // Time-based Returns
    public double DayReturn { get; set; }
    public double WeekReturn { get; set; }
    public double MonthReturn { get; set; }
    public double QuarterReturn { get; set; }
    public double YearReturn { get; set; }
    public double InceptionReturn { get; set; }

    // Risk-Adjusted Metrics
    public double CalmarRatio { get; set; }
    public double UlcerIndex { get; set; }
    public double PainIndex { get; set; }

    public DateTime CalculatedDate { get; set; }
}

/// <summary>
/// Asset type enumeration
/// </summary>
public enum AssetType
{
    Stock,
    ETF,
    Option,
    Future,
    Forex,
    Crypto,
    Bond,
    Commodity,
    REIT,
    MutualFund
}

/// <summary>
/// Account type enumeration
/// </summary>
public enum AccountType
{
    Cash,
    Margin,
    IRA,
    Roth,
    Trust,
    Corporate,
    Partnership,
    LLC
}