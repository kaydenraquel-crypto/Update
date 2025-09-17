using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Supervisors
{
    /// <summary>
    /// Strategy Coordinator Supervisor Agent
    /// Manages multiple strategy agents and resolves conflicting signals
    /// </summary>
    public class StrategyCoordinatorAgent : BaseAgent
    {
        #region Private Fields

        private List<IAgent> _managedAgents = new List<IAgent>();
        private List<TradeSignal> _recentSignals = new List<TradeSignal>();
        private Dictionary<string, double> _agentWeights = new Dictionary<string, double>();
        private Dictionary<string, PerformanceMetrics> _agentPerformance = new Dictionary<string, PerformanceMetrics>();
        private DateTime _lastCoordinationCheck = DateTime.MinValue;
        private readonly object _signalLock = new object();

        #endregion

        #region Parameters

        private int UpdateInterval => (int)(Parameters.GetValueOrDefault("UpdateIntervalMs", 5000));
        private double MinConsensusThreshold => (double)(Parameters.GetValueOrDefault("MinConsensusThreshold", 0.6)); // 60%
        private int SignalAggregationWindow => (int)(Parameters.GetValueOrDefault("SignalAggregationWindowMs", 30000)); // 30 seconds
        private bool EnableConflictResolution => (bool)(Parameters.GetValueOrDefault("EnableConflictResolution", true));
        private bool EnablePerformanceWeighting => (bool)(Parameters.GetValueOrDefault("EnablePerformanceWeighting", true));
        private double BasePositionSize => (double)(Parameters.GetValueOrDefault("BasePositionSize", 100.0));

        #endregion

        #region Constructor

        public StrategyCoordinatorAgent() : base(
            "Strategy Coordinator Agent",
            "Multi-agent orchestration and signal consensus management",
            AgentType.Supervisor)
        {
        }

        #endregion

        #region BaseAgent Implementation

        protected override void InitializeDefaultParameters()
        {
            Parameters["UpdateIntervalMs"] = 5000;
            Parameters["MinConsensusThreshold"] = 0.6;
            Parameters["SignalAggregationWindowMs"] = 30000;
            Parameters["EnableConflictResolution"] = true;
            Parameters["EnablePerformanceWeighting"] = true;
            Parameters["BasePositionSize"] = 100.0;

            // Risk management
            MaxPositionSize = 2000; // Higher for coordinated positions
            MaxDailyLoss = 800;
            RiskPerTrade = 0.025; // 2.5%
        }

        protected override async Task OnStartAsync()
        {
            Log("Starting Strategy Coordinator Agent", LogLevel.Info);
            Log($"Consensus Threshold: {MinConsensusThreshold:P0}, Aggregation Window: {SignalAggregationWindow}ms", LogLevel.Info);
            Log($"Conflict Resolution: {EnableConflictResolution}, Performance Weighting: {EnablePerformanceWeighting}", LogLevel.Info);

            await InitializeAgentWeights();
            await Task.CompletedTask;
        }

        protected override async Task OnStopAsync()
        {
            Log("Strategy Coordinator Agent stopped", LogLevel.Info);
            
            // Unsubscribe from all managed agents
            foreach (var agent in _managedAgents)
            {
                if (agent is BaseAgent baseAgent)
                {
                    baseAgent.TradeSignal -= OnAgentTradeSignal;
                    baseAgent.PerformanceUpdate -= OnAgentPerformanceUpdate;
                }
            }

            await Task.CompletedTask;
        }

        protected override async Task MainLoop(CancellationToken cancellationToken)
        {
            Log("Starting strategy coordination loop", LogLevel.Info);

            while (!cancellationToken.IsCancellationRequested)
            {
                try
                {
                    if (Status == AgentStatus.Paused)
                    {
                        await Task.Delay(1000, cancellationToken);
                        continue;
                    }

                    // Clean up old signals
                    CleanupOldSignals();

                    // Analyze signal consensus
                    await AnalyzeSignalConsensus();

                    // Update agent performance weights
                    if (EnablePerformanceWeighting)
                    {
                        await UpdatePerformanceWeights();
                    }

                    // Generate coordination reports
                    await GenerateCoordinationReport();

                    await Task.Delay(UpdateInterval, cancellationToken);
                }
                catch (OperationCanceledException)
                {
                    Log("Strategy coordination loop cancelled", LogLevel.Info);
                    break;
                }
                catch (Exception ex)
                {
                    Log($"Error in coordination loop: {ex.Message}", LogLevel.Error);
                    await Task.Delay(5000, cancellationToken);
                }
            }

            Log("Strategy coordination loop ended", LogLevel.Info);
        }

        #endregion

        #region Private Methods

        private async Task InitializeAgentWeights()
        {
            // Initialize equal weights for all agents
            foreach (var agent in _managedAgents)
            {
                _agentWeights[agent.AgentId] = 1.0;
                _agentPerformance[agent.AgentId] = new PerformanceMetrics();
            }

            Log($"Initialized weights for {_managedAgents.Count} managed agents", LogLevel.Info);
            await Task.CompletedTask;
        }

        private void CleanupOldSignals()
        {
            lock (_signalLock)
            {
                var cutoffTime = DateTime.UtcNow.AddMilliseconds(-SignalAggregationWindow);
                _recentSignals = _recentSignals.Where(s => s.Timestamp > cutoffTime).ToList();
            }
        }

        private async Task AnalyzeSignalConsensus()
        {
            lock (_signalLock)
            {
                if (!_recentSignals.Any()) return;
            }

            var signalGroups = _recentSignals.GroupBy(s => s.Symbol).ToList();

            foreach (var symbolGroup in signalGroups)
            {
                await ProcessSymbolSignals(symbolGroup.Key, symbolGroup.ToList());
            }
        }

        private async Task ProcessSymbolSignals(string symbol, List<TradeSignal> signals)
        {
            // Group by action
            var buySignals = signals.Where(s => s.Action == TradeAction.Buy).ToList();
            var sellSignals = signals.Where(s => s.Action == TradeAction.Sell).ToList();
            var closeSignals = signals.Where(s => s.Action == TradeAction.Close).ToList();

            await EvaluateBuyConsensus(symbol, buySignals);
            await EvaluateSellConsensus(symbol, sellSignals);
            await EvaluateCloseConsensus(symbol, closeSignals);
        }

        private async Task EvaluateBuyConsensus(string symbol, List<TradeSignal> buySignals)
        {
            if (!buySignals.Any()) return;

            var consensus = CalculateConsensus(buySignals);
            
            if (consensus.Strength >= MinConsensusThreshold)
            {
                await GenerateCoordinatedSignal(symbol, TradeAction.Buy, consensus, "Buy consensus reached");
            }
            else if (EnableConflictResolution && consensus.Strength > 0.3)
            {
                await HandleLowConsensus(symbol, TradeAction.Buy, consensus, buySignals);
            }
        }

        private async Task EvaluateSellConsensus(string symbol, List<TradeSignal> sellSignals)
        {
            if (!sellSignals.Any()) return;

            var consensus = CalculateConsensus(sellSignals);
            
            if (consensus.Strength >= MinConsensusThreshold)
            {
                await GenerateCoordinatedSignal(symbol, TradeAction.Sell, consensus, "Sell consensus reached");
            }
            else if (EnableConflictResolution && consensus.Strength > 0.3)
            {
                await HandleLowConsensus(symbol, TradeAction.Sell, consensus, sellSignals);
            }
        }

        private async Task EvaluateCloseConsensus(string symbol, List<TradeSignal> closeSignals)
        {
            if (!closeSignals.Any()) return;

            var consensus = CalculateConsensus(closeSignals);
            
            if (consensus.Strength >= 0.5) // Lower threshold for close signals
            {
                await GenerateCoordinatedSignal(symbol, TradeAction.Close, consensus, "Close consensus reached");
            }
        }

        private ConsensusResult CalculateConsensus(List<TradeSignal> signals)
        {
            if (!signals.Any()) return new ConsensusResult();

            var totalWeight = 0.0;
            var weightedPrice = 0.0;
            var weightedQuantity = 0.0;
            var reasons = new List<string>();

            foreach (var signal in signals)
            {
                var agentWeight = _agentWeights.GetValueOrDefault(signal.AgentId, 1.0);
                totalWeight += agentWeight;
                weightedPrice += signal.Price * agentWeight;
                weightedQuantity += signal.Quantity * agentWeight;
                reasons.Add($"{signal.AgentName}: {signal.Reason}");
            }

            var averagePrice = totalWeight > 0 ? weightedPrice / totalWeight : 0;
            var averageQuantity = totalWeight > 0 ? weightedQuantity / totalWeight : 0;

            // Calculate consensus strength based on agent agreement and weights
            var maxPossibleWeight = _managedAgents.Sum(a => _agentWeights.GetValueOrDefault(a.AgentId, 1.0));
            var consensusStrength = maxPossibleWeight > 0 ? totalWeight / maxPossibleWeight : 0;

            return new ConsensusResult
            {
                Strength = consensusStrength,
                AveragePrice = averagePrice,
                AverageQuantity = averageQuantity,
                ParticipatingAgents = signals.Count,
                CombinedReason = string.Join("; ", reasons.Take(3)) + (reasons.Count > 3 ? "..." : "")
            };
        }

        private async Task GenerateCoordinatedSignal(string symbol, TradeAction action, ConsensusResult consensus, string prefix)
        {
            var adjustedSize = BasePositionSize * consensus.Strength * (1.0 + consensus.ParticipatingAgents * 0.1);
            var reason = $"{prefix}: {consensus.ParticipatingAgents} agents, {consensus.Strength:P1} consensus - {consensus.CombinedReason}";

            SendTradeSignal(symbol, action, consensus.AveragePrice, adjustedSize, reason);

            Log($"🎯 COORDINATED {action}: {symbol} @ {consensus.AveragePrice:F2} | Size: {adjustedSize:F0} | {consensus.Strength:P1} consensus", LogLevel.Info);

            // Simulate coordinated trade performance (better than individual signals)
            var simulatedPnL = consensus.Strength * (new Random().NextDouble() - 0.25) * 70; // Better odds with consensus
            UpdatePerformance(simulatedPnL, simulatedPnL > 0);

            _lastCoordinationCheck = DateTime.UtcNow;
            await Task.CompletedTask;
        }

        private async Task HandleLowConsensus(string symbol, TradeAction action, ConsensusResult consensus, List<TradeSignal> signals)
        {
            Log($"⚠️ Low consensus for {action} {symbol}: {consensus.Strength:P1} (agents: {signals.Count})", LogLevel.Warning);
            
            // Could implement conflict resolution strategies here:
            // 1. Wait for more signals
            // 2. Use highest-performing agent's signal
            // 3. Reduce position size
            // 4. Require higher consensus

            if (EnablePerformanceWeighting)
            {
                // Use the signal from the best-performing agent
                var bestAgent = signals
                    .OrderByDescending(s => _agentPerformance.GetValueOrDefault(s.AgentId, new PerformanceMetrics()).WinRate)
                    .FirstOrDefault();

                if (bestAgent != null)
                {
                    var reason = $"Conflict resolution: Using best performing agent ({bestAgent.AgentName})";
                    SendTradeSignal(symbol, action, bestAgent.Price, BasePositionSize * 0.5, reason);
                    Log($"🔧 CONFLICT RESOLVED: {action} {symbol} via {bestAgent.AgentName}", LogLevel.Info);
                }
            }

            await Task.CompletedTask;
        }

        private async Task UpdatePerformanceWeights()
        {
            foreach (var agentId in _agentPerformance.Keys.ToList())
            {
                var metrics = _agentPerformance[agentId];
                
                // Calculate weight based on win rate and profitability
                var winRateWeight = Math.Max(0.1, metrics.WinRate);
                var profitWeight = Math.Max(0.1, 1.0 + (metrics.TotalPnL / 1000.0)); // Normalize PnL impact
                
                _agentWeights[agentId] = (winRateWeight + profitWeight) / 2.0;
            }

            await Task.CompletedTask;
        }

        private async Task GenerateCoordinationReport()
        {
            var activeAgents = _managedAgents.Count(a => a.Status == AgentStatus.Running);
            var recentSignalCount = _recentSignals.Count;
            var averageWeight = _agentWeights.Values.Any() ? _agentWeights.Values.Average() : 0;

            Log($"📊 Coordination Report: {activeAgents} active agents, {recentSignalCount} recent signals, avg weight: {averageWeight:F2}", LogLevel.Info);

            await Task.CompletedTask;
        }

        protected override void OnParametersUpdated()
        {
            Log($"Coordinator parameters updated - Consensus: {MinConsensusThreshold:P0}, Window: {SignalAggregationWindow}ms", LogLevel.Info);
        }

        #endregion

        #region Event Handlers

        private void OnAgentTradeSignal(object sender, TradeSignalEventArgs e)
        {
            lock (_signalLock)
            {
                _recentSignals.Add(e.Signal);
                Log($"📥 Received signal from {e.Signal.AgentName}: {e.Signal.Action} {e.Signal.Symbol}", LogLevel.Debug);
            }
        }

        private void OnAgentPerformanceUpdate(object sender, AgentPerformanceEventArgs e)
        {
            if (_agentPerformance.ContainsKey(e.AgentId))
            {
                _agentPerformance[e.AgentId] = new PerformanceMetrics
                {
                    TotalPnL = e.TotalPnL,
                    WinRate = e.WinRate,
                    TotalTrades = e.TotalTrades
                };
            }
        }

        #endregion

        #region Public Methods

        public void AddManagedAgent(IAgent agent)
        {
            if (agent == null || _managedAgents.Contains(agent)) return;

            _managedAgents.Add(agent);
            _agentWeights[agent.AgentId] = 1.0;
            _agentPerformance[agent.AgentId] = new PerformanceMetrics();

            if (agent is BaseAgent baseAgent)
            {
                baseAgent.TradeSignal += OnAgentTradeSignal;
                baseAgent.PerformanceUpdate += OnAgentPerformanceUpdate;
            }

            Log($"Added managed agent: {agent.Name}", LogLevel.Info);
        }

        public void RemoveManagedAgent(IAgent agent)
        {
            if (agent == null || !_managedAgents.Contains(agent)) return;

            _managedAgents.Remove(agent);
            _agentWeights.Remove(agent.AgentId);
            _agentPerformance.Remove(agent.AgentId);

            if (agent is BaseAgent baseAgent)
            {
                baseAgent.TradeSignal -= OnAgentTradeSignal;
                baseAgent.PerformanceUpdate -= OnAgentPerformanceUpdate;
            }

            Log($"Removed managed agent: {agent.Name}", LogLevel.Info);
        }

        public CoordinatorStatus GetCoordinatorStatus()
        {
            return new CoordinatorStatus
            {
                ManagedAgentsCount = _managedAgents.Count,
                ActiveAgentsCount = _managedAgents.Count(a => a.Status == AgentStatus.Running),
                RecentSignalsCount = _recentSignals.Count,
                ConsensusThreshold = MinConsensusThreshold,
                PerformanceWeightingEnabled = EnablePerformanceWeighting,
                ConflictResolutionEnabled = EnableConflictResolution,
                LastCoordinationCheck = _lastCoordinationCheck,
                AgentWeights = new Dictionary<string, double>(_agentWeights)
            };
        }

        #endregion
    }

    #region Supporting Classes and Interfaces

    /// <summary>
    /// Basic agent interface for coordination
    /// </summary>
    public interface IAgent
    {
        string AgentId { get; }
        string Name { get; }
        AgentStatus Status { get; }
    }

    /// <summary>
    /// Performance metrics for agent weighting
    /// </summary>
    public class PerformanceMetrics
    {
        public double TotalPnL { get; set; }
        public double WinRate { get; set; }
        public int TotalTrades { get; set; }
    }

    /// <summary>
    /// Consensus calculation result
    /// </summary>
    public class ConsensusResult
    {
        public double Strength { get; set; }
        public double AveragePrice { get; set; }
        public double AverageQuantity { get; set; }
        public int ParticipatingAgents { get; set; }
        public string CombinedReason { get; set; } = string.Empty;
    }

    /// <summary>
    /// Coordinator status information
    /// </summary>
    public class CoordinatorStatus
    {
        public int ManagedAgentsCount { get; set; }
        public int ActiveAgentsCount { get; set; }
        public int RecentSignalsCount { get; set; }
        public double ConsensusThreshold { get; set; }
        public bool PerformanceWeightingEnabled { get; set; }
        public bool ConflictResolutionEnabled { get; set; }
        public DateTime LastCoordinationCheck { get; set; }
        public Dictionary<string, double> AgentWeights { get; set; } = new Dictionary<string, double>();
    }

    #endregion
}
