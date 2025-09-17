using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using System.Collections.Concurrent;
using System.Text.Json;

namespace NovaSignal.Agents.Core
{
    /// <summary>
    /// Manager class for coordinating multiple trading agents
    /// Handles agent lifecycle, communication, and system-wide events
    /// </summary>
    public class AgentManager
    {
        #region Properties

        public bool IsRunning { get; private set; }
        public int ActiveAgentCount => _agents.Count(a => a.Value.Status == AgentStatus.Running);
        public int TotalAgentCount => _agents.Count;

        #endregion

        #region Events

        public event EventHandler<AgentStatusChangedEventArgs>? AgentStatusChanged;
        public event EventHandler<AgentLogEventArgs>? AgentLogMessage;
        public event EventHandler<TradeSignalEventArgs>? TradeSignalReceived;
        public event EventHandler<AgentPerformanceEventArgs>? AgentPerformanceUpdate;
        public event EventHandler<SystemEventArgs>? SystemEvent;

        #endregion

        #region Private Fields

        private readonly ConcurrentDictionary<string, BaseAgent> _agents;
        private readonly ConcurrentQueue<TradeSignal> _tradeSignalQueue;
        private readonly ConcurrentQueue<string> _systemLogQueue;
        private readonly object _lockObject = new object();

        #endregion

        #region Constructor

        public AgentManager()
        {
            _agents = new ConcurrentDictionary<string, BaseAgent>();
            _tradeSignalQueue = new ConcurrentQueue<TradeSignal>();
            _systemLogQueue = new ConcurrentQueue<string>();
        }

        #endregion

        #region Agent Management

        /// <summary>
        /// Register a new agent with the manager
        /// </summary>
        public void RegisterAgent(BaseAgent agent)
        {
            if (_agents.TryAdd(agent.AgentId, agent))
            {
                // Subscribe to agent events
                agent.StatusChanged += OnAgentStatusChanged;
                agent.LogMessage += OnAgentLogMessage;
                agent.TradeSignal += OnTradeSignalReceived;
                agent.PerformanceUpdate += OnAgentPerformanceUpdate;

                LogSystemEvent($"Agent registered: {agent.Name} ({agent.AgentId})", LogLevel.Info);
                OnSystemEvent(new SystemEventArgs($"Agent {agent.Name} registered", SystemEventType.AgentRegistered));
            }
            else
            {
                throw new InvalidOperationException($"Agent with ID {agent.AgentId} is already registered");
            }
        }

        /// <summary>
        /// Unregister an agent from the manager
        /// </summary>
        public async Task<bool> UnregisterAgentAsync(string agentId)
        {
            if (_agents.TryRemove(agentId, out BaseAgent? agent))
            {
                // Unsubscribe from events
                agent.StatusChanged -= OnAgentStatusChanged;
                agent.LogMessage -= OnAgentLogMessage;
                agent.TradeSignal -= OnTradeSignalReceived;
                agent.PerformanceUpdate -= OnAgentPerformanceUpdate;

                // Stop the agent if it's running
                if (agent.Status == AgentStatus.Running)
                {
                    await agent.StopAsync();
                }

                LogSystemEvent($"Agent unregistered: {agent.Name} ({agentId})", LogLevel.Info);
                OnSystemEvent(new SystemEventArgs($"Agent {agent.Name} unregistered", SystemEventType.AgentUnregistered));
                return true;
            }

            return false;
        }

        /// <summary>
        /// Get an agent by ID
        /// </summary>
        public BaseAgent? GetAgent(string agentId)
        {
            _agents.TryGetValue(agentId, out BaseAgent? agent);
            return agent;
        }

        /// <summary>
        /// Get all agents
        /// </summary>
        public List<BaseAgent> GetAllAgents()
        {
            return _agents.Values.ToList();
        }

        /// <summary>
        /// Get agents by type
        /// </summary>
        public List<BaseAgent> GetAgentsByType(AgentType type)
        {
            return _agents.Values.Where(a => a.Type == type).ToList();
        }

        /// <summary>
        /// Get agents by status
        /// </summary>
        public List<BaseAgent> GetAgentsByStatus(AgentStatus status)
        {
            return _agents.Values.Where(a => a.Status == status).ToList();
        }

        #endregion

        #region System Control

        /// <summary>
        /// Start all agents
        /// </summary>
        public async Task StartAllAgentsAsync()
        {
            LogSystemEvent("Starting all agents...", LogLevel.Info);
            OnSystemEvent(new SystemEventArgs("Starting all agents", SystemEventType.SystemStarting));

            var startTasks = _agents.Values.Select(agent => StartAgentSafelyAsync(agent));
            await Task.WhenAll(startTasks);

            IsRunning = true;
            LogSystemEvent($"All agents started. Active: {ActiveAgentCount}/{TotalAgentCount}", LogLevel.Info);
            OnSystemEvent(new SystemEventArgs("All agents started", SystemEventType.SystemStarted));
        }

        /// <summary>
        /// Stop all agents
        /// </summary>
        public async Task StopAllAgentsAsync()
        {
            LogSystemEvent("Stopping all agents...", LogLevel.Info);
            OnSystemEvent(new SystemEventArgs("Stopping all agents", SystemEventType.SystemStopping));

            var stopTasks = _agents.Values.Select(agent => StopAgentSafelyAsync(agent));
            await Task.WhenAll(stopTasks);

            IsRunning = false;
            LogSystemEvent("All agents stopped", LogLevel.Info);
            OnSystemEvent(new SystemEventArgs("All agents stopped", SystemEventType.SystemStopped));
        }

        /// <summary>
        /// Start a specific agent
        /// </summary>
        public async Task<bool> StartAgentAsync(string agentId)
        {
            if (_agents.TryGetValue(agentId, out BaseAgent? agent))
            {
                await StartAgentSafelyAsync(agent);
                return true;
            }
            return false;
        }

        /// <summary>
        /// Stop a specific agent
        /// </summary>
        public async Task<bool> StopAgentAsync(string agentId)
        {
            if (_agents.TryGetValue(agentId, out BaseAgent? agent))
            {
                await StopAgentSafelyAsync(agent);
                return true;
            }
            return false;
        }

        /// <summary>
        /// Pause a specific agent
        /// </summary>
        public async Task<bool> PauseAgentAsync(string agentId)
        {
            if (_agents.TryGetValue(agentId, out BaseAgent? agent))
            {
                await agent.PauseAsync();
                return true;
            }
            return false;
        }

        /// <summary>
        /// Resume a specific agent
        /// </summary>
        public async Task<bool> ResumeAgentAsync(string agentId)
        {
            if (_agents.TryGetValue(agentId, out BaseAgent? agent))
            {
                await agent.ResumeAsync();
                return true;
            }
            return false;
        }

        #endregion

        #region Status and Reporting

        /// <summary>
        /// Get system status summary
        /// </summary>
        public SystemStatusSummary GetSystemStatus()
        {
            var agents = _agents.Values.ToList();
            
            return new SystemStatusSummary
            {
                IsRunning = IsRunning,
                TotalAgents = TotalAgentCount,
                ActiveAgents = ActiveAgentCount,
                TotalPnL = agents.Sum(a => a.TotalPnL),
                DailyPnL = agents.Sum(a => a.DailyPnL),
                TotalTrades = agents.Sum(a => a.TotalTrades),
                AgentsSummary = agents.Select(a => a.GetStatusSummary()).ToList(),
                LastUpdated = DateTime.UtcNow
            };
        }

        /// <summary>
        /// Get all pending trade signals
        /// </summary>
        public List<TradeSignal> GetPendingTradeSignals()
        {
            var signals = new List<TradeSignal>();
            while (_tradeSignalQueue.TryDequeue(out TradeSignal? signal))
            {
                signals.Add(signal);
            }
            return signals;
        }

        /// <summary>
        /// Update agent parameters
        /// </summary>
        public void UpdateAgentParameters(string agentId, Dictionary<string, object> parameters)
        {
            if (_agents.TryGetValue(agentId, out BaseAgent? agent))
            {
                agent.UpdateParameters(parameters);
                LogSystemEvent($"Parameters updated for agent: {agent.Name}", LogLevel.Info);
            }
        }

        #endregion

        #region Private Methods

        private async Task StartAgentSafelyAsync(BaseAgent agent)
        {
            try
            {
                await agent.StartAsync();
            }
            catch (Exception ex)
            {
                LogSystemEvent($"Failed to start agent {agent.Name}: {ex.Message}", LogLevel.Error);
            }
        }

        private async Task StopAgentSafelyAsync(BaseAgent agent)
        {
            try
            {
                await agent.StopAsync();
            }
            catch (Exception ex)
            {
                LogSystemEvent($"Failed to stop agent {agent.Name}: {ex.Message}", LogLevel.Error);
            }
        }

        private void LogSystemEvent(string message, LogLevel level)
        {
            var logEntry = $"[{DateTime.Now:HH:mm:ss}] [SYSTEM] {message}";
            _systemLogQueue.Enqueue(logEntry);

            // Keep only last 500 system log entries
            if (_systemLogQueue.Count > 500)
            {
                _systemLogQueue.TryDequeue(out _);
            }
        }

        #endregion

        #region Event Handlers

        private void OnAgentStatusChanged(object? sender, AgentStatusChangedEventArgs e)
        {
            AgentStatusChanged?.Invoke(this, e);
        }

        private void OnAgentLogMessage(object? sender, AgentLogEventArgs e)
        {
            AgentLogMessage?.Invoke(this, e);
        }

        private void OnTradeSignalReceived(object? sender, TradeSignalEventArgs e)
        {
            _tradeSignalQueue.Enqueue(e.Signal);
            TradeSignalReceived?.Invoke(this, e);
        }

        private void OnAgentPerformanceUpdate(object? sender, AgentPerformanceEventArgs e)
        {
            AgentPerformanceUpdate?.Invoke(this, e);
        }

        private void OnSystemEvent(SystemEventArgs e)
        {
            SystemEvent?.Invoke(this, e);
        }

        #endregion
    }

    #region Supporting Classes

    /// <summary>
    /// System status summary
    /// </summary>
    public class SystemStatusSummary
    {
        public bool IsRunning { get; set; }
        public int TotalAgents { get; set; }
        public int ActiveAgents { get; set; }
        public double TotalPnL { get; set; }
        public double DailyPnL { get; set; }
        public int TotalTrades { get; set; }
        public List<AgentStatusSummary> AgentsSummary { get; set; } = new List<AgentStatusSummary>();
        public DateTime LastUpdated { get; set; }
    }

    /// <summary>
    /// System event types
    /// </summary>
    public enum SystemEventType
    {
        SystemStarting,
        SystemStarted,
        SystemStopping,
        SystemStopped,
        AgentRegistered,
        AgentUnregistered,
        EmergencyStop,
        ConfigurationChanged
    }

    /// <summary>
    /// System event arguments
    /// </summary>
    public class SystemEventArgs : EventArgs
    {
        public string Message { get; }
        public SystemEventType EventType { get; }
        public DateTime Timestamp { get; }

        public SystemEventArgs(string message, SystemEventType eventType)
        {
            Message = message;
            EventType = eventType;
            Timestamp = DateTime.UtcNow;
        }
    }

    #endregion
}
