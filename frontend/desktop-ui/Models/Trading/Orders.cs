using System;
using System.Collections.Generic;
using System.ComponentModel;

namespace NovaSignalDesktop.Models.Trading;

/// <summary>
/// Advanced order management with professional order types
/// </summary>
public class AdvancedOrder : INotifyPropertyChanged
{
    private OrderStatus _status;
    private double _filledQuantity;
    private double _avgFillPrice;

    public string OrderId { get; set; } = Guid.NewGuid().ToString();
    public string ClientOrderId { get; set; } = string.Empty;
    public string AccountId { get; set; } = string.Empty;

    // Basic Order Info
    public string Symbol { get; set; } = string.Empty;
    public OrderSide Side { get; set; }
    public OrderType Type { get; set; }
    public TimeInForce TimeInForce { get; set; }

    // Quantities and Prices
    public double Quantity { get; set; }
    public double FilledQuantity
    {
        get => _filledQuantity;
        set
        {
            _filledQuantity = value;
            OnPropertyChanged(nameof(FilledQuantity));
            OnPropertyChanged(nameof(RemainingQuantity));
            OnPropertyChanged(nameof(FillPercentage));
        }
    }

    public double RemainingQuantity => Quantity - FilledQuantity;
    public double FillPercentage => Quantity > 0 ? (FilledQuantity / Quantity) * 100 : 0;

    // Pricing
    public double? LimitPrice { get; set; }
    public double? StopPrice { get; set; }
    public double? TrailAmount { get; set; }
    public double? TrailPercent { get; set; }

    public double AvgFillPrice
    {
        get => _avgFillPrice;
        set
        {
            _avgFillPrice = value;
            OnPropertyChanged(nameof(AvgFillPrice));
        }
    }

    // Order Status
    public OrderStatus Status
    {
        get => _status;
        set
        {
            _status = value;
            OnPropertyChanged(nameof(Status));
        }
    }

    public string StatusMessage { get; set; } = string.Empty;

    // Timestamps
    public DateTime CreatedTime { get; set; } = DateTime.Now;
    public DateTime? SubmittedTime { get; set; }
    public DateTime? FilledTime { get; set; }
    public DateTime? CancelledTime { get; set; }
    public DateTime? ExpiredTime { get; set; }
    public DateTime? LastUpdated { get; set; }

    // Advanced Order Features
    public bool IsHidden { get; set; } // Iceberg/Hidden orders
    public double? DisplayQuantity { get; set; } // For iceberg orders
    public string Strategy { get; set; } = string.Empty; // TWAP, VWAP, etc.
    public Dictionary<string, object> StrategyParameters { get; set; } = new();

    // Bracket Order Components
    public string? ParentOrderId { get; set; }
    public List<string> ChildOrderIds { get; set; } = new();
    public double? TakeProfitPrice { get; set; }
    public double? StopLossPrice { get; set; }

    // OCO (One-Cancels-Other) Components
    public string? OcoGroupId { get; set; }
    public List<string> OcoOrderIds { get; set; } = new();

    // Execution Details
    public List<OrderFill> Fills { get; set; } = new();
    public double CommissionPaid { get; set; }
    public double Fees { get; set; }
    public string ExecutionVenue { get; set; } = string.Empty;

    // Risk and Compliance
    public bool IsRiskChecked { get; set; }
    public List<string> RiskWarnings { get; set; } = new();
    public bool RequiresApproval { get; set; }
    public string ApprovedBy { get; set; } = string.Empty;

    // Market Data Context
    public double MarketPrice { get; set; }
    public double Bid { get; set; }
    public double Ask { get; set; }
    public double Spread => Ask - Bid;

    public event PropertyChangedEventHandler? PropertyChanged;

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    /// <summary>
    /// Calculate estimated order value
    /// </summary>
    public double GetEstimatedValue()
    {
        return Type switch
        {
            OrderType.Market => Quantity * MarketPrice,
            OrderType.Limit => Quantity * (LimitPrice ?? MarketPrice),
            OrderType.Stop => Quantity * (StopPrice ?? MarketPrice),
            OrderType.StopLimit => Quantity * (LimitPrice ?? MarketPrice),
            _ => Quantity * MarketPrice
        };
    }

    /// <summary>
    /// Check if order can be cancelled
    /// </summary>
    public bool CanCancel()
    {
        return Status is OrderStatus.Pending or OrderStatus.PartiallyFilled or OrderStatus.Submitted;
    }

    /// <summary>
    /// Check if order can be modified
    /// </summary>
    public bool CanModify()
    {
        return Status is OrderStatus.Pending or OrderStatus.Submitted && Type != OrderType.Market;
    }
}

/// <summary>
/// Order fill execution details
/// </summary>
public class OrderFill
{
    public string FillId { get; set; } = Guid.NewGuid().ToString();
    public string OrderId { get; set; } = string.Empty;
    public DateTime FillTime { get; set; }
    public double Quantity { get; set; }
    public double Price { get; set; }
    public double Commission { get; set; }
    public double Fees { get; set; }
    public string ExecutionVenue { get; set; } = string.Empty;
    public string LiquidityType { get; set; } = string.Empty; // Maker/Taker
}

/// <summary>
/// Order book level 2 data
/// </summary>
public class OrderBookLevel
{
    public double Price { get; set; }
    public double Size { get; set; }
    public int OrderCount { get; set; }
    public DateTime Timestamp { get; set; }
}

/// <summary>
/// Level 2 market data
/// </summary>
public class Level2Data
{
    public string Symbol { get; set; } = string.Empty;
    public List<OrderBookLevel> Bids { get; set; } = new();
    public List<OrderBookLevel> Asks { get; set; } = new();
    public double BestBid => Bids.FirstOrDefault()?.Price ?? 0;
    public double BestAsk => Asks.FirstOrDefault()?.Price ?? 0;
    public double Spread => BestAsk - BestBid;
    public double MidPrice => (BestBid + BestAsk) / 2;
    public DateTime Timestamp { get; set; }
}

/// <summary>
/// Trading session information
/// </summary>
public class TradingSession
{
    public string Market { get; set; } = string.Empty;
    public SessionType Type { get; set; }
    public DateTime StartTime { get; set; }
    public DateTime EndTime { get; set; }
    public bool IsActive { get; set; }
    public TimeSpan TimeRemaining => IsActive ? EndTime - DateTime.Now : TimeSpan.Zero;
}

/// <summary>
/// Order management statistics
/// </summary>
public class OrderStatistics
{
    public int TotalOrders { get; set; }
    public int FilledOrders { get; set; }
    public int CancelledOrders { get; set; }
    public int RejectedOrders { get; set; }
    public double FillRate => TotalOrders > 0 ? (double)FilledOrders / TotalOrders * 100 : 0;

    public double AvgFillTime { get; set; } // in milliseconds
    public double AvgSlippage { get; set; } // in basis points
    public double TotalCommissions { get; set; }
    public double TotalFees { get; set; }

    public Dictionary<OrderType, int> OrdersByType { get; set; } = new();
    public Dictionary<string, int> OrdersBySymbol { get; set; } = new();
    public Dictionary<string, double> VolumeBySymbol { get; set; } = new();

    public DateTime LastUpdated { get; set; }
}

/// <summary>
/// Algorithmic order execution
/// </summary>
public class AlgoOrder : AdvancedOrder
{
    public string AlgorithmName { get; set; } = string.Empty;
    public AlgoStrategy Strategy { get; set; }
    public Dictionary<string, object> Parameters { get; set; } = new();

    // TWAP/VWAP Parameters
    public TimeSpan Duration { get; set; }
    public int Intervals { get; set; }
    public double ParticipationRate { get; set; } // % of volume

    // Implementation Shortfall Parameters
    public double RiskAversion { get; set; }
    public double Alpha { get; set; } // Expected alpha

    // Execution Progress
    public List<AlgoExecution> Executions { get; set; } = new();
    public double CompletionPercentage { get; set; }
    public TimeSpan ElapsedTime => DateTime.Now - CreatedTime;
    public TimeSpan RemainingTime { get; set; }

    // Performance Metrics
    public double VWAP { get; set; }
    public double ArrivalPrice { get; set; }
    public double ImplementationShortfall { get; set; }
    public double MarketImpact { get; set; }
    public double TimingRisk { get; set; }
}

/// <summary>
/// Algorithmic execution slice
/// </summary>
public class AlgoExecution
{
    public DateTime StartTime { get; set; }
    public DateTime EndTime { get; set; }
    public double TargetQuantity { get; set; }
    public double ExecutedQuantity { get; set; }
    public double AvgPrice { get; set; }
    public double VolumeParticipation { get; set; }
    public string Status { get; set; } = string.Empty;
}

/// <summary>
/// Order enumerations
/// </summary>
public enum OrderSide
{
    Buy,
    Sell,
    SellShort,
    BuyToCover
}

public enum OrderType
{
    Market,
    Limit,
    Stop,
    StopLimit,
    TrailingStop,
    TrailingStopLimit,
    MOC, // Market on Close
    LOC, // Limit on Close
    MOO, // Market on Open
    LOO, // Limit on Open
    Iceberg,
    TWAP,
    VWAP,
    IS // Implementation Shortfall
}

public enum OrderStatus
{
    Pending,
    Submitted,
    PartiallyFilled,
    Filled,
    Cancelled,
    Rejected,
    Expired,
    Replaced,
    PendingCancel,
    PendingReplace
}

public enum TimeInForce
{
    Day,
    GTC, // Good Till Cancelled
    IOC, // Immediate or Cancel
    FOK, // Fill or Kill
    GTD, // Good Till Date
    OPG, // At the Opening
    CLS  // At the Close
}

public enum SessionType
{
    PreMarket,
    Regular,
    AfterHours,
    Extended
}

public enum AlgoStrategy
{
    TWAP,   // Time Weighted Average Price
    VWAP,   // Volume Weighted Average Price
    IS,     // Implementation Shortfall
    POV,    // Percentage of Volume
    Iceberg,
    Sniper,
    Stealth
}