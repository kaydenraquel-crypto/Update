using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services.Agents;

public class RiskMonitorAgent : IAgent
{
    public string Id => "risk-monitor";
    public string Name => "Portfolio Risk Monitor";
    public string Description => "Continuously monitors portfolio risk metrics including VaR, concentration risk, and correlation analysis";
    public AgentState State { get; private set; } = AgentState.Stopped;
    public string[] RequestedTokens => new[] { "portfolio-read", "risk-write", "alerts-write" };

    public event Action<string>? Log;

    private CancellationTokenSource? _cts;
    private DateTime _lastRiskCheck = DateTime.MinValue;
    private readonly Dictionary<string, double> _positionSizes = new();
    private readonly Dictionary<string, double> _priceHistory = new();

    public async Task<bool> StartAsync(CancellationToken ct = default)
    {
        if (State == AgentState.Running || State == AgentState.Starting) return true;
        
        _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        State = AgentState.Starting;
        Log?.Invoke("🛡️ Risk Monitor Agent starting...");
        
        _ = Task.Run(MonitorRiskAsync, _cts.Token);
        State = AgentState.Running;
        
        Log?.Invoke("✅ Risk monitoring active - watching portfolio metrics");
        return true;
    }

    public Task StopAsync(CancellationToken ct = default)
    {
        try { _cts?.Cancel(); } catch { }
        State = AgentState.Stopped;
        Log?.Invoke("🛑 Risk Monitor Agent stopped");
        return Task.CompletedTask;
    }

    private async Task MonitorRiskAsync()
    {
        try
        {
            while (!_cts?.Token.IsCancellationRequested == true)
            {
                if (DateTime.Now - _lastRiskCheck >= TimeSpan.FromMinutes(3))
                {
                    await AnalyzePortfolioRiskAsync();
                    _lastRiskCheck = DateTime.Now;
                }
                
                await Task.Delay(TimeSpan.FromMinutes(1), _cts.Token);
            }
        }
        catch (OperationCanceledException)
        {
            Log?.Invoke("📊 Risk monitoring cancelled");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Risk monitoring error: {ex.Message}");
            State = AgentState.Error;
        }
    }

    private async Task AnalyzePortfolioRiskAsync()
    {
        try
        {
            Log?.Invoke("🔍 Analyzing portfolio risk metrics...");
            
            // Simulate portfolio data (in real implementation, would fetch from portfolio service)
            await UpdatePortfolioDataAsync();
            
            // Calculate risk metrics
            var concentrationRisk = CalculateConcentrationRisk();
            var portfolioVar = CalculateValueAtRisk();
            var volatility = CalculatePortfolioVolatility();
            var correlation = CalculateCorrelationRisk();
            
            // Risk assessment
            var riskLevel = AssessOverallRisk(concentrationRisk, portfolioVar, volatility, correlation);
            
            Log?.Invoke($"📊 Risk Summary: {riskLevel}");
            Log?.Invoke($"   • Concentration Risk: {concentrationRisk:F1}% (threshold: 25%)");
            Log?.Invoke($"   • Daily VaR (95%): {portfolioVar:F1}%");
            Log?.Invoke($"   • Portfolio Volatility: {volatility:F1}%");
            Log?.Invoke($"   • Correlation Risk: {correlation:F1}%");
            
            // Generate alerts for high risk conditions
            if (concentrationRisk > 25)
                Log?.Invoke("⚠️ HIGH CONCENTRATION RISK: Single position exceeds 25% of portfolio");
                
            if (portfolioVar > 5)
                Log?.Invoke("⚠️ HIGH VAR ALERT: Daily VaR exceeds 5%");
                
            if (correlation > 80)
                Log?.Invoke("⚠️ HIGH CORRELATION: Portfolio positions highly correlated");
                
            if (volatility > 30)
                Log?.Invoke("⚠️ HIGH VOLATILITY: Portfolio volatility exceeds 30%");
        }
        catch (Exception ex)
        {
            Log?.Invoke($"❌ Risk analysis failed: {ex.Message}");
        }
    }

    private async Task UpdatePortfolioDataAsync()
    {
        // Simulate portfolio positions
        var random = new Random();
        _positionSizes.Clear();
        _positionSizes["AAPL"] = 15000 + random.NextDouble() * 10000;
        _positionSizes["MSFT"] = 12000 + random.NextDouble() * 8000;
        _positionSizes["GOOGL"] = 18000 + random.NextDouble() * 12000;
        _positionSizes["TSLA"] = 8000 + random.NextDouble() * 15000;
        _positionSizes["NVDA"] = 10000 + random.NextDouble() * 10000;
        
        await Task.Delay(50); // Simulate data fetch
    }

    private double CalculateConcentrationRisk()
    {
        if (!_positionSizes.Any()) return 0;
        
        var totalValue = _positionSizes.Values.Sum();
        var maxPosition = _positionSizes.Values.Max();
        
        return (maxPosition / totalValue) * 100;
    }

    private double CalculateValueAtRisk()
    {
        // Simplified VaR calculation using Monte Carlo simulation
        var random = new Random();
        var scenarios = new List<double>();
        
        for (int i = 0; i < 1000; i++)
        {
            var portfolioReturn = 0.0;
            foreach (var position in _positionSizes)
            {
                var dailyReturn = random.NextGaussian() * 0.02; // 2% daily volatility
                portfolioReturn += (position.Value / _positionSizes.Values.Sum()) * dailyReturn;
            }
            scenarios.Add(portfolioReturn);
        }
        
        scenarios.Sort();
        var var95 = Math.Abs(scenarios[(int)(scenarios.Count * 0.05)]) * 100;
        return var95;
    }

    private double CalculatePortfolioVolatility()
    {
        // Simplified volatility calculation
        var random = new Random();
        var weights = _positionSizes.Values.Select(v => v / _positionSizes.Values.Sum()).ToArray();
        var volatilities = new[] { 25.0, 20.0, 22.0, 45.0, 35.0 }; // Individual stock volatilities
        
        var portfolioVol = 0.0;
        for (int i = 0; i < weights.Length; i++)
        {
            portfolioVol += Math.Pow(weights[i] * volatilities[i], 2);
        }
        
        return Math.Sqrt(portfolioVol);
    }

    private double CalculateCorrelationRisk()
    {
        // Simulate correlation between positions
        var random = new Random();
        var avgCorrelation = 0.3 + random.NextDouble() * 0.6; // 0.3 to 0.9
        return avgCorrelation * 100;
    }

    private string AssessOverallRisk(double concentration, double var, double volatility, double correlation)
    {
        var riskScore = 0;
        
        if (concentration > 25) riskScore += 2;
        else if (concentration > 20) riskScore += 1;
        
        if (var > 5) riskScore += 2;
        else if (var > 3) riskScore += 1;
        
        if (volatility > 30) riskScore += 2;
        else if (volatility > 25) riskScore += 1;
        
        if (correlation > 80) riskScore += 2;
        else if (correlation > 70) riskScore += 1;
        
        return riskScore switch
        {
            >= 6 => "🔴 HIGH RISK",
            >= 4 => "🟡 MEDIUM RISK", 
            >= 2 => "🟢 LOW-MEDIUM RISK",
            _ => "🟢 LOW RISK"
        };
    }
}

// Extension method for Gaussian random numbers
public static class RandomExtensions
{
    private static double? _nextGaussian;
    
    public static double NextGaussian(this Random random, double mean = 0, double stdDev = 1)
    {
        if (_nextGaussian.HasValue)
        {
            var result = _nextGaussian.Value;
            _nextGaussian = null;
            return mean + stdDev * result;
        }
        
        double u1 = 1.0 - random.NextDouble();
        double u2 = 1.0 - random.NextDouble();
        double z0 = Math.Sqrt(-2.0 * Math.Log(u1)) * Math.Cos(2.0 * Math.PI * u2);
        double z1 = Math.Sqrt(-2.0 * Math.Log(u1)) * Math.Sin(2.0 * Math.PI * u2);
        
        _nextGaussian = z1;
        return mean + stdDev * z0;
    }
}