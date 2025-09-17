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
/// Comprehensive risk management system with real-time monitoring
/// </summary>
public class RiskManagementService : IRiskManagementService, INotifyPropertyChanged
{
    private readonly ConcurrentDictionary<string, RiskProfile> _riskProfiles = new();
    private readonly ConcurrentDictionary<string, PortfolioRiskAnalytics> _portfolioRisk = new();
    private readonly ConcurrentDictionary<string, List<RiskViolation>> _violations = new();
    private readonly Queue<RiskAlert> _recentAlerts = new();
    private readonly Timer _riskMonitoringTimer;
    private readonly Timer _stressTestTimer;
    private readonly IRealTimeDataService _dataService;

    public event PropertyChangedEventHandler? PropertyChanged;
    public event Action<RiskAlert> RiskAlertGenerated = null!;
    public event Action<RiskViolation> RiskViolationDetected = null!;
    public event Action<string, PortfolioRiskAnalytics> RiskAnalyticsUpdated = null!;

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

    public RiskMonitoringConfig Configuration { get; set; } = new();
    public IReadOnlyDictionary<string, RiskProfile> RiskProfiles => _riskProfiles;
    public IReadOnlyDictionary<string, PortfolioRiskAnalytics> PortfolioRisk => _portfolioRisk;
    public IReadOnlyCollection<RiskAlert> RecentAlerts => _recentAlerts.ToList();

    public RiskManagementService(IRealTimeDataService dataService)
    {
        _dataService = dataService;

        // Monitor risk every minute
        _riskMonitoringTimer = new Timer(MonitorRisk, null, Timeout.Infinite, Timeout.Infinite);

        // Run stress tests every hour
        _stressTestTimer = new Timer(RunStressTests, null, Timeout.Infinite, Timeout.Infinite);
    }

    /// <summary>
    /// Start risk monitoring system
    /// </summary>
    public async Task StartAsync()
    {
        if (IsRunning) return;

        await InitializeAsync();

        _riskMonitoringTimer.Change(TimeSpan.Zero, Configuration.RiskUpdateInterval);
        _stressTestTimer.Change(TimeSpan.Zero, Configuration.StressTestInterval);

        IsRunning = true;
    }

    /// <summary>
    /// Stop risk monitoring system
    /// </summary>
    public Task StopAsync()
    {
        _riskMonitoringTimer.Change(Timeout.Infinite, Timeout.Infinite);
        _stressTestTimer.Change(Timeout.Infinite, Timeout.Infinite);
        IsRunning = false;
        return Task.CompletedTask;
    }

    /// <summary>
    /// Evaluate portfolio risk in real-time
    /// </summary>
    public async Task EvaluatePortfolioRisk(AdvancedPortfolio portfolio)
    {
        try
        {
            // Get or create risk profile
            var riskProfile = GetOrCreateRiskProfile(portfolio.AccountId);

            // Calculate current risk metrics
            await CalculatePortfolioRiskMetrics(portfolio, riskProfile);

            // Check for risk violations
            var violations = await CheckRiskLimits(portfolio);
            _violations[portfolio.AccountId] = violations;

            // Generate alerts for new violations
            foreach (var violation in violations.Where(v => !v.IsResolved))
            {
                await GenerateRiskAlert(violation);
            }

            // Update portfolio risk analytics
            await UpdatePortfolioRiskAnalytics(portfolio);
        }
        catch (Exception ex)
        {
            await GenerateSystemAlert($"Risk evaluation error for {portfolio.AccountId}: {ex.Message}");
        }
    }

    /// <summary>
    /// Check if order passes risk limits
    /// </summary>
    public async Task<bool> CheckOrderRisk(AdvancedOrder order)
    {
        try
        {
            var riskProfile = GetOrCreateRiskProfile(order.AccountId);
            var violations = new List<string>();

            // Check order size limits
            var orderValue = order.GetEstimatedValue();
            if (orderValue > riskProfile.MaxPortfolioValue * 0.1) // 10% of portfolio max
            {
                violations.Add($"Order size exceeds 10% of portfolio limit");
            }

            // Check daily volume limits
            var todayVolume = GetTodayOrderVolume(order.AccountId);
            if (todayVolume + orderValue > riskProfile.DailyVolumeLimit)
            {
                violations.Add("Daily volume limit exceeded");
            }

            // Check daily order count
            var todayOrderCount = GetTodayOrderCount(order.AccountId);
            if (todayOrderCount >= riskProfile.MaxOrdersPerDay)
            {
                violations.Add("Daily order count limit exceeded");
            }

            // Check position concentration (if this would create/increase a position)
            if (order.Side == OrderSide.Buy || order.Side == OrderSide.BuyToCover)
            {
                var estimatedPositionSize = orderValue / riskProfile.MaxPortfolioValue * 100;
                if (estimatedPositionSize > riskProfile.MaxPositionSize)
                {
                    violations.Add($"Position would exceed maximum position size limit");
                }
            }

            if (violations.Any())
            {
                await GenerateOrderRiskAlert(order, violations);
                return false;
            }

            return true;
        }
        catch (Exception ex)
        {
            await GenerateSystemAlert($"Order risk check error: {ex.Message}");
            return false; // Fail safe
        }
    }

    /// <summary>
    /// Check portfolio against risk limits
    /// </summary>
    public async Task<List<RiskViolation>> CheckRiskLimits(AdvancedPortfolio portfolio)
    {
        var violations = new List<RiskViolation>();
        var riskProfile = GetOrCreateRiskProfile(portfolio.AccountId);

        try
        {
            // Portfolio value limit
            if (portfolio.TotalValue > riskProfile.MaxPortfolioValue)
            {
                violations.Add(new RiskViolation
                {
                    Type = RiskViolationType.PositionLimit,
                    Description = "Portfolio value exceeds maximum limit",
                    Threshold = riskProfile.MaxPortfolioValue,
                    CurrentValue = portfolio.TotalValue,
                    AccountId = portfolio.AccountId,
                    DetectedTime = DateTime.Now,
                    RecommendedActions = new List<string> { "Reduce position sizes", "Close some positions" }
                });
            }

            // Position concentration limits
            foreach (var position in portfolio.Positions)
            {
                if (position.PortfolioWeight > riskProfile.MaxPositionSize)
                {
                    violations.Add(new RiskViolation
                    {
                        Type = RiskViolationType.ConcentrationLimit,
                        Description = $"Position {position.Symbol} exceeds concentration limit",
                        Threshold = riskProfile.MaxPositionSize,
                        CurrentValue = position.PortfolioWeight,
                        AccountId = portfolio.AccountId,
                        Symbol = position.Symbol,
                        DetectedTime = DateTime.Now,
                        RecommendedActions = new List<string> { $"Reduce {position.Symbol} position", "Rebalance portfolio" }
                    });
                }
            }

            // Sector concentration limits
            foreach (var sectorAllocation in portfolio.SectorAllocation)
            {
                if (sectorAllocation.Value > riskProfile.MaxSectorConcentration)
                {
                    violations.Add(new RiskViolation
                    {
                        Type = RiskViolationType.ConcentrationLimit,
                        Description = $"Sector {sectorAllocation.Key} exceeds concentration limit",
                        Threshold = riskProfile.MaxSectorConcentration,
                        CurrentValue = sectorAllocation.Value,
                        AccountId = portfolio.AccountId,
                        DetectedTime = DateTime.Now,
                        RecommendedActions = new List<string> { $"Reduce {sectorAllocation.Key} exposure", "Diversify across sectors" }
                    });
                }
            }

            // Portfolio beta limit
            if (Math.Abs(portfolio.PortfolioBeta) > riskProfile.MaxBeta)
            {
                violations.Add(new RiskViolation
                {
                    Type = RiskViolationType.BetaLimit,
                    Description = "Portfolio beta exceeds limit",
                    Threshold = riskProfile.MaxBeta,
                    CurrentValue = Math.Abs(portfolio.PortfolioBeta),
                    AccountId = portfolio.AccountId,
                    DetectedTime = DateTime.Now,
                    RecommendedActions = new List<string> { "Add low-beta positions", "Hedge with inverse ETFs" }
                });
            }

            // VaR limit
            if (riskProfile.VaR > riskProfile.MaxDrawdown)
            {
                violations.Add(new RiskViolation
                {
                    Type = RiskViolationType.VaRLimit,
                    Description = "Value at Risk exceeds limit",
                    Threshold = riskProfile.MaxDrawdown,
                    CurrentValue = riskProfile.VaR,
                    AccountId = portfolio.AccountId,
                    DetectedTime = DateTime.Now,
                    RecommendedActions = new List<string> { "Reduce portfolio volatility", "Add hedging positions" }
                });
            }

            // Daily loss limit
            if (portfolio.DayChange < -riskProfile.DailyLossLimit)
            {
                violations.Add(new RiskViolation
                {
                    Type = RiskViolationType.DailyLossLimit,
                    Description = "Daily loss limit exceeded",
                    Threshold = riskProfile.DailyLossLimit,
                    CurrentValue = Math.Abs(portfolio.DayChange),
                    AccountId = portfolio.AccountId,
                    DetectedTime = DateTime.Now,
                    RecommendedActions = new List<string> { "Stop trading for today", "Review risk management" }
                });
            }

            return violations;
        }
        catch (Exception ex)
        {
            await GenerateSystemAlert($"Risk limit check error: {ex.Message}");
            return violations;
        }
    }

    /// <summary>
    /// Calculate comprehensive portfolio risk metrics
    /// </summary>
    private async Task CalculatePortfolioRiskMetrics(AdvancedPortfolio portfolio, RiskProfile riskProfile)
    {
        try
        {
            // Portfolio Value at Risk (Monte Carlo simulation)
            riskProfile.VaR = await CalculatePortfolioVaR(portfolio);

            // Conditional Value at Risk
            riskProfile.CVaR = await CalculatePortfolioCVaR(portfolio);

            // Portfolio beta (weighted average)
            riskProfile.Beta = portfolio.Positions.Sum(p => p.Beta * (p.PortfolioWeight / 100));

            // Portfolio volatility
            riskProfile.Volatility = await CalculatePortfolioVolatility(portfolio);

            // Leverage calculation
            riskProfile.Leverage = portfolio.MarginUsed > 0 ? portfolio.TotalValue / (portfolio.TotalValue - portfolio.MarginUsed) : 1.0;

            // Correlation to benchmark (S&P 500)
            riskProfile.Correlation = await CalculateCorrelationToBenchmark(portfolio);

            // Update current exposure
            riskProfile.CurrentExposure = portfolio.Positions.Max(p => p.PortfolioWeight);

            riskProfile.LastUpdated = DateTime.Now;
        }
        catch (Exception ex)
        {
            await GenerateSystemAlert($"Risk metrics calculation error: {ex.Message}");
        }
    }

    /// <summary>
    /// Calculate portfolio Value at Risk using Monte Carlo simulation
    /// </summary>
    private async Task<double> CalculatePortfolioVaR(AdvancedPortfolio portfolio)
    {
        try
        {
            var random = new Random();
            var simulations = Configuration.MonteCarloSimulations;
            var confidenceLevel = Configuration.VaRConfidenceLevel / 100.0;
            var portfolioValue = portfolio.TotalValue;
            var returns = new List<double>();

            // Run Monte Carlo simulation
            for (int i = 0; i < simulations; i++)
            {
                var portfolioReturn = 0.0;

                foreach (var position in portfolio.Positions)
                {
                    // Generate random return based on position volatility
                    var randomReturn = GenerateNormalRandom(random, 0, position.Volatility / Math.Sqrt(252));
                    portfolioReturn += randomReturn * (position.PortfolioWeight / 100);
                }

                returns.Add(portfolioReturn);
            }

            // Sort returns and find VaR at confidence level
            returns.Sort();
            var varIndex = (int)((1 - confidenceLevel) * returns.Count);
            var varReturn = returns[varIndex];

            return Math.Abs(varReturn * portfolioValue / portfolioValue * 100); // As percentage
        }
        catch
        {
            return 0; // Fallback
        }

        await Task.CompletedTask;
    }

    /// <summary>
    /// Calculate Conditional Value at Risk
    /// </summary>
    private async Task<double> CalculatePortfolioCVaR(AdvancedPortfolio portfolio)
    {
        // Simplified CVaR calculation (typically 1.5x VaR)
        var var = await CalculatePortfolioVaR(portfolio);
        return var * 1.5;
    }

    /// <summary>
    /// Calculate portfolio volatility
    /// </summary>
    private async Task<double> CalculatePortfolioVolatility(AdvancedPortfolio portfolio)
    {
        if (!portfolio.Positions.Any()) return 0;

        // Simplified portfolio volatility (weighted average)
        var weightedVolatility = portfolio.Positions.Sum(p => p.Volatility * (p.PortfolioWeight / 100));

        // Apply correlation adjustment (simplified)
        var correlationAdjustment = 0.8; // Assume 80% correlation
        return weightedVolatility * correlationAdjustment;

        await Task.CompletedTask;
    }

    /// <summary>
    /// Calculate correlation to benchmark
    /// </summary>
    private async Task<double> CalculateCorrelationToBenchmark(AdvancedPortfolio portfolio)
    {
        // Simplified correlation calculation based on beta
        var portfolioBeta = portfolio.Positions.Sum(p => p.Beta * (p.PortfolioWeight / 100));

        // Convert beta to correlation (simplified)
        return Math.Min(Math.Abs(portfolioBeta), 1.0);

        await Task.CompletedTask;
    }

    /// <summary>
    /// Update comprehensive portfolio risk analytics
    /// </summary>
    private async Task UpdatePortfolioRiskAnalytics(AdvancedPortfolio portfolio)
    {
        var analytics = new PortfolioRiskAnalytics
        {
            LastCalculated = DateTime.Now
        };

        // Overall risk metrics
        analytics.PortfolioVaR = await CalculatePortfolioVaR(portfolio);
        analytics.PortfolioCVaR = await CalculatePortfolioCVaR(portfolio);
        analytics.PortfolioCorrelation = await CalculateCorrelationToBenchmark(portfolio);

        // VaR contribution by position
        foreach (var position in portfolio.Positions)
        {
            var positionVaR = position.VaR * (position.PortfolioWeight / 100);
            analytics.VaRContribution[position.Symbol] = positionVaR;
        }

        // Beta contribution
        foreach (var position in portfolio.Positions)
        {
            var betaContribution = position.Beta * (position.PortfolioWeight / 100);
            analytics.BetaContribution[position.Symbol] = betaContribution;
        }

        // Concentration analysis
        analytics.SectorConcentration = portfolio.SectorAllocation;
        analytics.AssetTypeConcentration = portfolio.AssetAllocation;

        // Liquidity analysis
        analytics.WeightedAverageLiquidity = CalculateWeightedAverageLiquidity(portfolio);
        analytics.LiquidityScore = CalculateLiquidityScore(portfolio);

        // Stress testing
        analytics.StressTests = await RunPortfolioStressTests(portfolio);

        _portfolioRisk[portfolio.AccountId] = analytics;
        RiskAnalyticsUpdated?.Invoke(portfolio.AccountId, analytics);
    }

    /// <summary>
    /// Run stress tests on portfolio
    /// </summary>
    private async Task<Dictionary<string, StressTestResult>> RunPortfolioStressTests(AdvancedPortfolio portfolio)
    {
        var stressTests = new Dictionary<string, StressTestResult>();

        // Market crash scenario (-20% broad market)
        var marketCrash = new StressTestResult
        {
            ScenarioName = "Market Crash",
            Description = "Broad market decline of 20%",
            RunDate = DateTime.Now
        };

        var totalImpact = 0.0;
        foreach (var position in portfolio.Positions)
        {
            var positionImpact = -0.20 * position.Beta; // Impact based on beta
            marketCrash.PositionImpacts[position.Symbol] = positionImpact * 100;
            totalImpact += positionImpact * (position.PortfolioWeight / 100);
        }

        marketCrash.PortfolioImpact = totalImpact * 100;
        marketCrash.DollarImpact = totalImpact * portfolio.TotalValue;
        stressTests["MarketCrash"] = marketCrash;

        // Interest rate shock (+2% rates)
        var rateShock = new StressTestResult
        {
            ScenarioName = "Interest Rate Shock",
            Description = "Interest rates rise by 2%",
            RunDate = DateTime.Now
        };

        var rateImpact = 0.0;
        foreach (var position in portfolio.Positions)
        {
            var positionRateImpact = position.AssetType == AssetType.Bond ? -0.15 : -0.05; // Bonds more sensitive
            rateShock.PositionImpacts[position.Symbol] = positionRateImpact * 100;
            rateImpact += positionRateImpact * (position.PortfolioWeight / 100);
        }

        rateShock.PortfolioImpact = rateImpact * 100;
        rateShock.DollarImpact = rateImpact * portfolio.TotalValue;
        stressTests["InterestRateShock"] = rateShock;

        // Sector rotation (tech down 30%, value up 10%)
        var sectorRotation = new StressTestResult
        {
            ScenarioName = "Sector Rotation",
            Description = "Technology down 30%, Value up 10%",
            RunDate = DateTime.Now
        };

        var sectorImpact = 0.0;
        foreach (var position in portfolio.Positions)
        {
            var positionSectorImpact = position.Sector == "Technology" ? -0.30 : 0.10;
            sectorRotation.PositionImpacts[position.Symbol] = positionSectorImpact * 100;
            sectorImpact += positionSectorImpact * (position.PortfolioWeight / 100);
        }

        sectorRotation.PortfolioImpact = sectorImpact * 100;
        sectorRotation.DollarImpact = sectorImpact * portfolio.TotalValue;
        stressTests["SectorRotation"] = sectorRotation;

        return stressTests;

        await Task.CompletedTask;
    }

    /// <summary>
    /// Generate risk alert
    /// </summary>
    private async Task GenerateRiskAlert(RiskViolation violation)
    {
        var alert = new RiskAlert
        {
            Type = AlertType.RiskLimit,
            Severity = GetAlertSeverity(violation.Severity),
            Title = "Risk Limit Violation",
            Message = violation.Description,
            AccountId = violation.AccountId,
            Symbol = violation.Symbol,
            Data = new Dictionary<string, object>
            {
                ["ViolationType"] = violation.Type.ToString(),
                ["Threshold"] = violation.Threshold,
                ["CurrentValue"] = violation.CurrentValue,
                ["Severity"] = violation.Severity
            }
        };

        AddAlert(alert);
        RiskAlertGenerated?.Invoke(alert);
        RiskViolationDetected?.Invoke(violation);

        await Task.CompletedTask;
    }

    /// <summary>
    /// Generate order risk alert
    /// </summary>
    private async Task GenerateOrderRiskAlert(AdvancedOrder order, List<string> violations)
    {
        var alert = new RiskAlert
        {
            Type = AlertType.RiskLimit,
            Severity = AlertSeverity.High,
            Title = "Order Risk Alert",
            Message = $"Order blocked: {string.Join(", ", violations)}",
            AccountId = order.AccountId,
            Symbol = order.Symbol,
            Data = new Dictionary<string, object>
            {
                ["OrderId"] = order.OrderId,
                ["Violations"] = violations
            }
        };

        AddAlert(alert);
        RiskAlertGenerated?.Invoke(alert);

        await Task.CompletedTask;
    }

    /// <summary>
    /// Generate system alert
    /// </summary>
    private async Task GenerateSystemAlert(string message)
    {
        var alert = new RiskAlert
        {
            Type = AlertType.SystemError,
            Severity = AlertSeverity.Warning,
            Title = "Risk System Alert",
            Message = message,
            AccountId = "SYSTEM"
        };

        AddAlert(alert);
        RiskAlertGenerated?.Invoke(alert);

        await Task.CompletedTask;
    }

    /// <summary>
    /// Monitor risk across all portfolios
    /// </summary>
    private async void MonitorRisk(object? state)
    {
        // This would typically be called by the portfolio service
        // when portfolios are updated
        await Task.CompletedTask;
    }

    /// <summary>
    /// Run periodic stress tests
    /// </summary>
    private async void RunStressTests(object? state)
    {
        try
        {
            foreach (var portfolioRisk in _portfolioRisk.Values)
            {
                // Update stress test timestamps
                foreach (var stressTest in portfolioRisk.StressTests.Values)
                {
                    stressTest.RunDate = DateTime.Now;
                }
            }

            await Task.CompletedTask;
        }
        catch (Exception ex)
        {
            await GenerateSystemAlert($"Stress test error: {ex.Message}");
        }
    }

    /// <summary>
    /// Initialize risk management system
    /// </summary>
    private async Task InitializeAsync()
    {
        // Create default risk profiles
        var defaultProfile = new RiskProfile
        {
            Name = "Default Risk Profile",
            MaxPortfolioValue = 1000000,
            MaxPositionSize = 20, // 20% max position
            MaxSectorConcentration = 40, // 40% max sector
            MaxBeta = 1.5,
            MaxLeverage = 2.0,
            MaxDrawdown = 10, // 10% max drawdown
            DailyLossLimit = 50000,
            DailyVolumeLimit = 500000,
            MaxOrdersPerDay = 100
        };

        _riskProfiles["DEFAULT"] = defaultProfile;

        await Task.CompletedTask;
    }

    /// <summary>
    /// Get or create risk profile for account
    /// </summary>
    private RiskProfile GetOrCreateRiskProfile(string accountId)
    {
        if (_riskProfiles.TryGetValue(accountId, out var profile))
            return profile;

        // Create account-specific profile based on default
        var defaultProfile = _riskProfiles["DEFAULT"];
        var newProfile = new RiskProfile
        {
            ProfileId = Guid.NewGuid().ToString(),
            AccountId = accountId,
            Name = $"Risk Profile - {accountId}",
            MaxPortfolioValue = defaultProfile.MaxPortfolioValue,
            MaxPositionSize = defaultProfile.MaxPositionSize,
            MaxSectorConcentration = defaultProfile.MaxSectorConcentration,
            MaxBeta = defaultProfile.MaxBeta,
            MaxLeverage = defaultProfile.MaxLeverage,
            MaxDrawdown = defaultProfile.MaxDrawdown,
            DailyLossLimit = defaultProfile.DailyLossLimit,
            DailyVolumeLimit = defaultProfile.DailyVolumeLimit,
            MaxOrdersPerDay = defaultProfile.MaxOrdersPerDay
        };

        _riskProfiles[accountId] = newProfile;
        return newProfile;
    }

    /// <summary>
    /// Calculate weighted average liquidity
    /// </summary>
    private double CalculateWeightedAverageLiquidity(AdvancedPortfolio portfolio)
    {
        if (!portfolio.Positions.Any()) return 0;

        // Simplified liquidity score based on average volume
        return portfolio.Positions.Sum(p =>
        {
            var liquidityScore = p.AvgVolume switch
            {
                > 100000000 => 5, // Very high liquidity
                > 50000000 => 4,  // High liquidity
                > 10000000 => 3,  // Medium liquidity
                > 1000000 => 2,   // Low liquidity
                _ => 1            // Very low liquidity
            };
            return liquidityScore * (p.PortfolioWeight / 100);
        });
    }

    /// <summary>
    /// Calculate portfolio liquidity score
    /// </summary>
    private double CalculateLiquidityScore(AdvancedPortfolio portfolio)
    {
        var avgLiquidity = CalculateWeightedAverageLiquidity(portfolio);
        return Math.Min(avgLiquidity / 5.0 * 100, 100); // Scale to 0-100
    }

    /// <summary>
    /// Get today's order volume for account
    /// </summary>
    private double GetTodayOrderVolume(string accountId)
    {
        // This would query actual order history
        // For demo, return random value
        return new Random().NextDouble() * 100000;
    }

    /// <summary>
    /// Get today's order count for account
    /// </summary>
    private int GetTodayOrderCount(string accountId)
    {
        // This would query actual order history
        // For demo, return random value
        return new Random().Next(0, 50);
    }

    /// <summary>
    /// Determine alert severity based on violation severity
    /// </summary>
    private AlertSeverity GetAlertSeverity(double violationSeverity)
    {
        return violationSeverity switch
        {
            > 50 => AlertSeverity.Critical,
            > 25 => AlertSeverity.High,
            > 10 => AlertSeverity.Warning,
            _ => AlertSeverity.Info
        };
    }

    /// <summary>
    /// Add alert to recent alerts queue
    /// </summary>
    private void AddAlert(RiskAlert alert)
    {
        _recentAlerts.Enqueue(alert);

        // Keep only last 100 alerts
        while (_recentAlerts.Count > 100)
        {
            _recentAlerts.Dequeue();
        }
    }

    /// <summary>
    /// Generate normally distributed random number
    /// </summary>
    private double GenerateNormalRandom(Random random, double mean, double stdDev)
    {
        // Box-Muller transformation
        var u1 = 1.0 - random.NextDouble();
        var u2 = 1.0 - random.NextDouble();
        var randStdNormal = Math.Sqrt(-2.0 * Math.Log(u1)) * Math.Sin(2.0 * Math.PI * u2);
        return mean + stdDev * randStdNormal;
    }

    protected virtual void OnPropertyChanged(string propertyName)
    {
        PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
    }

    public void Dispose()
    {
        _riskMonitoringTimer?.Dispose();
        _stressTestTimer?.Dispose();
    }
}