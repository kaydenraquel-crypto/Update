using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Linq;

namespace NovaSignalDesktop.Models.Trading;

/// <summary>
/// Real-time market data feed
/// </summary>
public class MarketDataSnapshot : INotifyPropertyChanged
{
    private double _lastPrice;
    private double _change;
    private double _changePercent;
    private long _volume;

    public string Symbol { get; set; } = string.Empty;
    public string Exchange { get; set; } = string.Empty;
    public AssetType AssetType { get; set; }

    // Price Data
    public double LastPrice
    {
        get => _lastPrice;
        set
        {
            _lastPrice = value;
            OnPropertyChanged(nameof(LastPrice));
        }
    }

    public double Bid { get; set; }
    public double Ask { get; set; }
    public double BidSize { get; set; }
    public double AskSize { get; set; }
    public double Spread => Ask - Bid;
    public double MidPrice => (Bid + Ask) / 2;

    // Daily Statistics
    public double Open { get; set; }
    public double High { get; set; }
    public double Low { get; set; }
    public double PreviousClose { get; set; }

    public double Change
    {
        get => _change;
        set
        {
            _change = value;
            OnPropertyChanged(nameof(Change));
        }
    }

    public double ChangePercent
    {
        get => _changePercent;
        set
        {
            _changePercent = value;
            OnPropertyChanged(nameof(ChangePercent));
        }
    }

    // Volume Data
    public long Volume
    {
        get => _volume;
        set
        {
            _volume = value;
            OnPropertyChanged(nameof(Volume));
        }
    }

    public long AverageVolume { get; set; }
    public double VolumeRatio => AverageVolume > 0 ? (double)Volume / AverageVolume : 0;

    // Advanced Metrics
    public double VWAP { get; set; } // Volume Weighted Average Price
    public double Beta { get; set; }
    public double ImpliedVolatility { get; set; }
    public double MarketCap { get; set; }
    public double PE { get; set; }
    public double DividendYield { get; set; }
    public double EPS { get; set; }

    // Technical Indicators
    public double RSI { get; set; }
    public double SMA20 { get; set; }
    public double SMA50 { get; set; }
    public double SMA200 { get; set; }
    public double EMA12 { get; set; }
    public double EMA26 { get; set; }
    public double MACD { get; set; }
    public double MACDSignal { get; set; }
    public double BollingerUpper { get; set; }
    public double BollingerLower { get; set; }

    // Timestamps
    public DateTime LastUpdate { get; set; }
    public DateTime LastTradeTime { get; set; }
    public TradingSession CurrentSession { get; set; } = new();

    // Market Status
    public MarketStatus Status { get; set; }
    public bool IsHalted { get; set; }
    public string HaltReason { get; set; } = string.Empty;

    public event PropertyChangedEventHandler? PropertyChanged;

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    /// <summary>
    /// Update price and calculate changes
    /// </summary>
    public void UpdatePrice(double newPrice)
    {
        LastPrice = newPrice;
        Change = LastPrice - PreviousClose;
        ChangePercent = PreviousClose > 0 ? (Change / PreviousClose) * 100 : 0;
        LastUpdate = DateTime.Now;
    }
}

/// <summary>
/// Market scanner for finding trading opportunities
/// </summary>
public class MarketScanResult
{
    public string Symbol { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string Sector { get; set; } = string.Empty;
    public string Exchange { get; set; } = string.Empty;

    // Price Metrics
    public double Price { get; set; }
    public double Change { get; set; }
    public double ChangePercent { get; set; }
    public long Volume { get; set; }
    public double VolumeRatio { get; set; }

    // Scanner Specific Metrics
    public double ScannerScore { get; set; }
    public string ScannerReason { get; set; } = string.Empty;
    public List<string> Signals { get; set; } = new();

    // Market Data
    public double MarketCap { get; set; }
    public double PE { get; set; }
    public double Beta { get; set; }
    public double RSI { get; set; }

    public DateTime ScanTime { get; set; }
}

/// <summary>
/// Market scanner criteria
/// </summary>
public class ScanCriteria
{
    public string Name { get; set; } = string.Empty;
    public ScanType Type { get; set; }

    // Price Filters
    public double? MinPrice { get; set; }
    public double? MaxPrice { get; set; }
    public double? MinChange { get; set; }
    public double? MaxChange { get; set; }
    public double? MinChangePercent { get; set; }
    public double? MaxChangePercent { get; set; }

    // Volume Filters
    public long? MinVolume { get; set; }
    public double? MinVolumeRatio { get; set; }
    public double? MinDollarVolume { get; set; }

    // Fundamental Filters
    public double? MinMarketCap { get; set; }
    public double? MaxMarketCap { get; set; }
    public double? MinPE { get; set; }
    public double? MaxPE { get; set; }
    public double? MinBeta { get; set; }
    public double? MaxBeta { get; set; }

    // Technical Filters
    public double? MinRSI { get; set; }
    public double? MaxRSI { get; set; }
    public bool? AboveSMA20 { get; set; }
    public bool? AboveSMA50 { get; set; }
    public bool? AboveSMA200 { get; set; }
    public bool? BullishMACD { get; set; }

    // Sector/Exchange Filters
    public List<string> Sectors { get; set; } = new();
    public List<string> Exchanges { get; set; } = new();
    public List<AssetType> AssetTypes { get; set; } = new();

    // Custom Criteria
    public Dictionary<string, object> CustomFilters { get; set; } = new();

    public int MaxResults { get; set; } = 100;
    public string SortBy { get; set; } = "ChangePercent";
    public bool SortDescending { get; set; } = true;
}

/// <summary>
/// Watchlist with real-time monitoring
/// </summary>
public class Watchlist : INotifyPropertyChanged
{
    private string _name = string.Empty;

    public string Id { get; set; } = Guid.NewGuid().ToString();
    public string Name
    {
        get => _name;
        set
        {
            _name = value;
            OnPropertyChanged(nameof(Name));
        }
    }

    public string Description { get; set; } = string.Empty;
    public WatchlistType Type { get; set; }
    public List<WatchlistItem> Items { get; set; } = new();
    public List<PriceAlert> Alerts { get; set; } = new();

    // Display Settings
    public List<string> VisibleColumns { get; set; } = new()
    {
        "Symbol", "LastPrice", "Change", "ChangePercent", "Volume"
    };

    public string SortColumn { get; set; } = "ChangePercent";
    public bool SortDescending { get; set; } = true;

    // Auto-refresh settings
    public bool AutoRefresh { get; set; } = true;
    public TimeSpan RefreshInterval { get; set; } = TimeSpan.FromSeconds(5);

    public DateTime Created { get; set; } = DateTime.Now;
    public DateTime LastModified { get; set; } = DateTime.Now;
    public string CreatedBy { get; set; } = string.Empty;

    public event PropertyChangedEventHandler? PropertyChanged;

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    /// <summary>
    /// Add symbol to watchlist
    /// </summary>
    public void AddSymbol(string symbol, string? notes = null)
    {
        if (Items.Any(i => i.Symbol.Equals(symbol, StringComparison.OrdinalIgnoreCase)))
            return;

        Items.Add(new WatchlistItem
        {
            Symbol = symbol.ToUpper(),
            Notes = notes ?? string.Empty,
            AddedDate = DateTime.Now
        });

        LastModified = DateTime.Now;
    }

    /// <summary>
    /// Remove symbol from watchlist
    /// </summary>
    public void RemoveSymbol(string symbol)
    {
        var item = Items.FirstOrDefault(i => i.Symbol.Equals(symbol, StringComparison.OrdinalIgnoreCase));
        if (item != null)
        {
            Items.Remove(item);
            LastModified = DateTime.Now;
        }
    }
}

/// <summary>
/// Watchlist item with tracking data
/// </summary>
public class WatchlistItem
{
    public string Symbol { get; set; } = string.Empty;
    public string Notes { get; set; } = string.Empty;
    public DateTime AddedDate { get; set; }

    // Target Prices
    public double? TargetPrice { get; set; }
    public double? StopLoss { get; set; }

    // Position Intent
    public OrderSide? IntendedSide { get; set; }
    public double? IntendedQuantity { get; set; }

    // Market Data (populated by service)
    public MarketDataSnapshot? MarketData { get; set; }
}

/// <summary>
/// Price alerts for watchlists
/// </summary>
public class PriceAlert
{
    public string AlertId { get; set; } = Guid.NewGuid().ToString();
    public string Symbol { get; set; } = string.Empty;
    public AlertCondition Condition { get; set; }
    public double TargetPrice { get; set; }
    public bool IsEnabled { get; set; } = true;
    public bool IsTriggered { get; set; }
    public DateTime? TriggeredTime { get; set; }
    public DateTime Created { get; set; } = DateTime.Now;
    public DateTime? Expires { get; set; }
    public string Message { get; set; } = string.Empty;
    public NotificationMethod NotificationMethod { get; set; }
}

/// <summary>
/// Market heat map data
/// </summary>
public class HeatMapData
{
    public string Symbol { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string Sector { get; set; } = string.Empty;
    public double MarketCap { get; set; }
    public double ChangePercent { get; set; }
    public double Volume { get; set; }
    public double Weight { get; set; } // For index weighting
    public HeatMapColor Color => GetHeatMapColor();

    private HeatMapColor GetHeatMapColor()
    {
        return ChangePercent switch
        {
            > 5 => HeatMapColor.DarkGreen,
            > 2 => HeatMapColor.Green,
            > 0.5 => HeatMapColor.LightGreen,
            > -0.5 => HeatMapColor.Neutral,
            > -2 => HeatMapColor.LightRed,
            > -5 => HeatMapColor.Red,
            _ => HeatMapColor.DarkRed
        };
    }
}

/// <summary>
/// Economic events and announcements
/// </summary>
public class EconomicEvent
{
    public string EventId { get; set; } = Guid.NewGuid().ToString();
    public string Title { get; set; } = string.Empty;
    public string Country { get; set; } = string.Empty;
    public string Category { get; set; } = string.Empty;
    public EventImportance Importance { get; set; }

    public DateTime ReleaseTime { get; set; }
    public string TimeZone { get; set; } = "EST";

    // Data
    public string Indicator { get; set; } = string.Empty;
    public string Period { get; set; } = string.Empty;
    public double? ActualValue { get; set; }
    public double? ForecastValue { get; set; }
    public double? PreviousValue { get; set; }
    public string Unit { get; set; } = string.Empty;

    // Market Impact
    public List<string> AffectedSymbols { get; set; } = new();
    public List<string> AffectedSectors { get; set; } = new();
    public MarketImpact ExpectedImpact { get; set; }

    public string Description { get; set; } = string.Empty;
    public string Source { get; set; } = string.Empty;
}

/// <summary>
/// Market overview and indices
/// </summary>
public class MarketOverview
{
    // Major Indices
    public Dictionary<string, IndexData> Indices { get; set; } = new();

    // Market Breadth
    public int Advancing { get; set; }
    public int Declining { get; set; }
    public int Unchanged { get; set; }
    public double AdvanceDeclineRatio => Declining > 0 ? (double)Advancing / Declining : 0;

    // New Highs/Lows
    public int NewHighs { get; set; }
    public int NewLows { get; set; }

    // Volume
    public long TotalVolume { get; set; }
    public double VolumeRatio { get; set; }

    // Volatility
    public double VIX { get; set; }
    public double VIXChange { get; set; }

    // Sectors
    public Dictionary<string, SectorPerformance> Sectors { get; set; } = new();

    // Global Markets
    public Dictionary<string, MarketDataSnapshot> GlobalIndices { get; set; } = new();

    // Commodities
    public Dictionary<string, MarketDataSnapshot> Commodities { get; set; } = new();

    // Currencies
    public Dictionary<string, MarketDataSnapshot> Currencies { get; set; } = new();

    public DateTime LastUpdate { get; set; }
    public MarketStatus OverallStatus { get; set; }
}

/// <summary>
/// Index data for market overview
/// </summary>
public class IndexData
{
    public string Symbol { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public double Value { get; set; }
    public double Change { get; set; }
    public double ChangePercent { get; set; }
    public long Volume { get; set; }
    public double High { get; set; }
    public double Low { get; set; }
    public DateTime LastUpdate { get; set; }
}

/// <summary>
/// Sector performance data
/// </summary>
public class SectorPerformance
{
    public string Sector { get; set; } = string.Empty;
    public double ChangePercent { get; set; }
    public double Volume { get; set; }
    public int CompaniesUp { get; set; }
    public int CompaniesDown { get; set; }
    public List<string> TopPerformers { get; set; } = new();
    public List<string> BottomPerformers { get; set; } = new();
}

/// <summary>
/// Trading session and market hours
/// </summary>
public class MarketHours
{
    public string Market { get; set; } = string.Empty;
    public string TimeZone { get; set; } = string.Empty;
    public DateTime Date { get; set; }
    public bool IsOpen { get; set; }

    public TimeSpan PreMarketStart { get; set; }
    public TimeSpan PreMarketEnd { get; set; }
    public TimeSpan RegularStart { get; set; }
    public TimeSpan RegularEnd { get; set; }
    public TimeSpan AfterHoursStart { get; set; }
    public TimeSpan AfterHoursEnd { get; set; }

    public SessionType CurrentSession { get; set; }
    public TimeSpan? TimeToNextSession { get; set; }

    public bool IsHoliday { get; set; }
    public string HolidayName { get; set; } = string.Empty;
}

/// <summary>
/// Market data enumerations
/// </summary>
public enum MarketStatus
{
    PreMarket,
    Open,
    Closed,
    AfterHours,
    Holiday,
    Halted
}

public enum ScanType
{
    TopGainers,
    TopLosers,
    MostActive,
    HighVolume,
    NewHighs,
    NewLows,
    BreakoutUp,
    BreakoutDown,
    TechnicalBuy,
    TechnicalSell,
    Custom
}

public enum WatchlistType
{
    Personal,
    Shared,
    System,
    Screener
}

public enum AlertCondition
{
    Above,
    Below,
    Crosses,
    PercentChange,
    VolumeSpike
}

public enum NotificationMethod
{
    Desktop,
    Email,
    SMS,
    Push,
    Audio
}

public enum HeatMapColor
{
    DarkGreen,
    Green,
    LightGreen,
    Neutral,
    LightRed,
    Red,
    DarkRed
}

public enum EventImportance
{
    Low,
    Medium,
    High,
    Critical
}

public enum MarketImpact
{
    None,
    Low,
    Medium,
    High,
    Extreme
}