using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Linq;

namespace NovaSignalDesktop.Models.Trading;

/// <summary>
/// Real-time risk management and monitoring
/// </summary>
public class RiskProfile : INotifyPropertyChanged
{
    private double _currentExposure;
    private RiskLevel _riskLevel;

    public string ProfileId { get; set; } = Guid.NewGuid().ToString();
    public string AccountId { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;

    // Risk Limits
    public double MaxPortfolioValue { get; set; }
    public double MaxPositionSize { get; set; } // As percentage of portfolio
    public double MaxSectorConcentration { get; set; } // Max % in any sector
    public double MaxBeta { get; set; }
    public double MaxLeverage { get; set; }
    public double MaxDrawdown { get; set; }

    // Daily Limits
    public double DailyLossLimit { get; set; }
    public double DailyVolumeLimit { get; set; }
    public int MaxOrdersPerDay { get; set; }

    // Current Risk Metrics
    public double CurrentExposure
    {
        get => _currentExposure;
        set
        {
            _currentExposure = value;
            OnPropertyChanged(nameof(CurrentExposure));
            UpdateRiskLevel();
        }
    }

    public RiskLevel RiskLevel
    {
        get => _riskLevel;
        private set
        {
            _riskLevel = value;
            OnPropertyChanged(nameof(RiskLevel));
        }
    }

    public double VaR { get; set; } // Value at Risk (1-day, 95%)
    public double CVaR { get; set; } // Conditional Value at Risk
    public double Beta { get; set; }
    public double Volatility { get; set; }
    public double Leverage { get; set; }
    public double Correlation { get; set; } // Portfolio correlation to benchmark

    // Risk Violations
    public List<RiskViolation> ActiveViolations { get; set; } = new();
    public List<RiskAlert> RecentAlerts { get; set; } = new();

    public DateTime LastUpdated { get; set; }
    public bool IsActive { get; set; } = true;

    public event PropertyChangedEventHandler? PropertyChanged;

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    private void UpdateRiskLevel()
    {
        var riskScore = CalculateRiskScore();
        RiskLevel = riskScore switch
        {
            < 30 => RiskLevel.Low,
            < 60 => RiskLevel.Medium,
            < 80 => RiskLevel.High,
            _ => RiskLevel.Critical
        };
    }

    private double CalculateRiskScore()
    {
        var scores = new List<double>();

        // Portfolio concentration risk
        if (MaxPositionSize > 0)
            scores.Add((CurrentExposure / MaxPositionSize) * 25);

        // Volatility risk
        if (Volatility > 0.3) scores.Add(25);
        else if (Volatility > 0.2) scores.Add(15);

        // Beta risk
        if (Math.Abs(Beta) > 1.5) scores.Add(20);
        else if (Math.Abs(Beta) > 1.2) scores.Add(10);

        // VaR risk
        if (VaR > 0.05) scores.Add(20); // 5% portfolio at risk
        else if (VaR > 0.03) scores.Add(10);

        // Leverage risk
        if (Leverage > 2.0) scores.Add(15);
        else if (Leverage > 1.5) scores.Add(8);

        return scores.Sum();
    }
}

/// <summary>
/// Risk violation tracking
/// </summary>
public class RiskViolation
{
    public string ViolationId { get; set; } = Guid.NewGuid().ToString();
    public RiskViolationType Type { get; set; }
    public string Description { get; set; } = string.Empty;
    public double Threshold { get; set; }
    public double CurrentValue { get; set; }
    public double Severity => Math.Abs(CurrentValue - Threshold) / Threshold * 100;
    public DateTime DetectedTime { get; set; }
    public DateTime? ResolvedTime { get; set; }
    public bool IsResolved => ResolvedTime.HasValue;
    public string AccountId { get; set; } = string.Empty;
    public string Symbol { get; set; } = string.Empty;
    public List<string> RecommendedActions { get; set; } = new();
}

/// <summary>
/// Real-time risk alerts
/// </summary>
public class RiskAlert
{
    public string AlertId { get; set; } = Guid.NewGuid().ToString();
    public AlertType Type { get; set; }
    public AlertSeverity Severity { get; set; }
    public string Title { get; set; } = string.Empty;
    public string Message { get; set; } = string.Empty;
    public DateTime Timestamp { get; set; } = DateTime.Now;
    public bool IsAcknowledged { get; set; }
    public string AccountId { get; set; } = string.Empty;
    public string Symbol { get; set; } = string.Empty;
    public Dictionary<string, object> Data { get; set; } = new();
}

/// <summary>
/// Position risk analysis
/// </summary>
public class PositionRisk
{
    public string Symbol { get; set; } = string.Empty;
    public double MarketValue { get; set; }
    public double PortfolioWeight { get; set; }

    // Risk Metrics
    public double VaR { get; set; }
    public double CVaR { get; set; }
    public double Beta { get; set; }
    public double Volatility { get; set; }
    public double DollarVolatility => MarketValue * Volatility;

    // Greeks (for options)
    public double Delta { get; set; }
    public double Gamma { get; set; }
    public double Theta { get; set; }
    public double Vega { get; set; }
    public double Rho { get; set; }

    // Liquidity Risk
    public double AverageDailyVolume { get; set; }
    public double VolumeRatio { get; set; } // Position size / ADV
    public double BidAskSpread { get; set; }
    public LiquidityRating LiquidityRating { get; set; }

    // Concentration Risk
    public double SectorWeight { get; set; }
    public double CorrelationToPortfolio { get; set; }

    // Stress Test Results
    public Dictionary<string, double> StressScenarios { get; set; } = new();

    public DateTime LastUpdated { get; set; }
}

/// <summary>
/// Portfolio risk analytics
/// </summary>
public class PortfolioRiskAnalytics
{
    // Overall Risk Metrics
    public double PortfolioVaR { get; set; }
    public double PortfolioCVaR { get; set; }
    public double ExpectedShortfall { get; set; }
    public double TailRisk { get; set; }

    // Decomposition Analysis
    public Dictionary<string, double> VaRContribution { get; set; } = new(); // By position
    public Dictionary<string, double> BetaContribution { get; set; } = new();
    public Dictionary<string, double> VolatilityContribution { get; set; } = new();

    // Correlation Analysis
    public double[,] CorrelationMatrix { get; set; } = new double[0, 0];
    public List<string> Symbols { get; set; } = new();
    public double PortfolioCorrelation { get; set; }

    // Concentration Risk
    public Dictionary<string, double> SectorConcentration { get; set; } = new();
    public Dictionary<string, double> RegionConcentration { get; set; } = new();
    public Dictionary<AssetType, double> AssetTypeConcentration { get; set; } = new();

    // Liquidity Analysis
    public double WeightedAverageLiquidity { get; set; }
    public double LiquidityScore { get; set; }
    public Dictionary<LiquidityRating, double> LiquidityDistribution { get; set; } = new();

    // Stress Testing
    public Dictionary<string, StressTestResult> StressTests { get; set; } = new();

    // Factor Exposure
    public Dictionary<string, double> FactorExposures { get; set; } = new();

    public DateTime LastCalculated { get; set; }
}

/// <summary>
/// Stress test scenario and results
/// </summary>
public class StressTestResult
{
    public string ScenarioName { get; set; } = string.Empty;
    public string Description { get; set; } = string.Empty;
    public Dictionary<string, double> MarketShocks { get; set; } = new(); // Symbol -> % change
    public double PortfolioImpact { get; set; } // Total portfolio % change
    public double DollarImpact { get; set; }
    public Dictionary<string, double> PositionImpacts { get; set; } = new();
    public DateTime RunDate { get; set; }
}

/// <summary>
/// Risk monitoring service configuration
/// </summary>
public class RiskMonitoringConfig
{
    // Update Frequencies
    public TimeSpan RiskUpdateInterval { get; set; } = TimeSpan.FromMinutes(1);
    public TimeSpan VaRCalculationInterval { get; set; } = TimeSpan.FromMinutes(5);
    public TimeSpan StressTestInterval { get; set; } = TimeSpan.FromHours(1);

    // Alert Thresholds
    public double VaRAlertThreshold { get; set; } = 0.03; // 3% portfolio risk
    public double ConcentrationAlertThreshold { get; set; } = 0.20; // 20% in single position
    public double LeverageAlertThreshold { get; set; } = 2.0;
    public double DrawdownAlertThreshold { get; set; } = 0.10; // 10% drawdown

    // Notification Settings
    public bool EnableEmailAlerts { get; set; } = true;
    public bool EnablePushNotifications { get; set; } = true;
    public bool EnableAudioAlerts { get; set; } = false;
    public List<string> NotificationRecipients { get; set; } = new();

    // Risk Engine Settings
    public int VaRConfidenceLevel { get; set; } = 95; // 95% confidence
    public int VaRHistoryDays { get; set; } = 252; // 1 year
    public bool UseParametricVaR { get; set; } = false; // Use Monte Carlo by default
    public int MonteCarloSimulations { get; set; } = 10000;

    public bool IsEnabled { get; set; } = true;
}

/// <summary>
/// Risk limit breach actions
/// </summary>
public class RiskAction
{
    public string ActionId { get; set; } = Guid.NewGuid().ToString();
    public RiskActionType Type { get; set; }
    public string Description { get; set; } = string.Empty;
    public bool IsAutomated { get; set; }
    public Dictionary<string, object> Parameters { get; set; } = new();
    public DateTime CreatedTime { get; set; } = DateTime.Now;
    public DateTime? ExecutedTime { get; set; }
    public bool IsExecuted => ExecutedTime.HasValue;
    public string ExecutedBy { get; set; } = string.Empty;
    public string Result { get; set; } = string.Empty;
}

/// <summary>
/// Margin and leverage monitoring
/// </summary>
public class MarginInfo
{
    public double BuyingPower { get; set; }
    public double UsedMargin { get; set; }
    public double AvailableMargin => BuyingPower - UsedMargin;
    public double MarginUtilization => BuyingPower > 0 ? (UsedMargin / BuyingPower) * 100 : 0;

    public double MaintenanceMargin { get; set; }
    public double ExcessMargin => AvailableMargin - MaintenanceMargin;
    public bool IsMarginCall => ExcessMargin < 0;

    public double Leverage { get; set; }
    public double MaxLeverage { get; set; }
    public bool IsLeverageExceeded => Leverage > MaxLeverage;

    public List<MarginRequirement> Requirements { get; set; } = new();
    public DateTime LastUpdated { get; set; }
}

/// <summary>
/// Position-specific margin requirements
/// </summary>
public class MarginRequirement
{
    public string Symbol { get; set; } = string.Empty;
    public double InitialMargin { get; set; }
    public double MaintenanceMargin { get; set; }
    public double MarginRate { get; set; }
    public AssetType AssetType { get; set; }
    public bool IsShort { get; set; }
}

/// <summary>
/// Risk level enumeration
/// </summary>
public enum RiskLevel
{
    Low,
    Medium,
    High,
    Critical
}

/// <summary>
/// Risk violation types
/// </summary>
public enum RiskViolationType
{
    PositionLimit,
    ConcentrationLimit,
    VaRLimit,
    LeverageLimit,
    DrawdownLimit,
    VolatilityLimit,
    BetaLimit,
    LiquidityLimit,
    MarginCall,
    DailyLossLimit
}

/// <summary>
/// Alert types
/// </summary>
public enum AlertType
{
    RiskLimit,
    MarketMovement,
    PositionChange,
    OrderExecution,
    SystemError,
    DataQuality,
    Compliance
}

/// <summary>
/// Alert severity levels
/// </summary>
public enum AlertSeverity
{
    Info,
    Warning,
    High,
    Critical
}

/// <summary>
/// Liquidity ratings
/// </summary>
public enum LiquidityRating
{
    VeryHigh,  // ADV > $100M
    High,      // ADV > $50M
    Medium,    // ADV > $10M
    Low,       // ADV > $1M
    VeryLow    // ADV < $1M
}

/// <summary>
/// Risk action types
/// </summary>
public enum RiskActionType
{
    Alert,
    Block,
    ForceClose,
    ReducePosition,
    HedgePosition,
    UpdateLimits,
    RequireApproval,
    StopTrading
}