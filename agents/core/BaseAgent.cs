using System;
using System.Collections.Generic;
using System.Threading;
using System.Threading.Tasks;
using System.Text.Json;

namespace NovaSignal.Agents.Core
{
    /// <summary>
    /// Base class for all NovaAgent trading agents
    /// Provides core functionality for lifecycle management, logging, and communication
    /// </summary>
    public abstract class BaseAgent : IDisposable
    {
        #region Properties
        
        public string AgentId { get; private set; }
        public string Name { get; protected set; }
        public string Description { get; protected set; }
        public AgentStatus Status { get; protected set; }
        public AgentType Type { get; protected set; }
        public DateTime CreatedAt { get; private set; }
        public DateTime LastActiveAt { get; protected set; }
        
        // Performance Metrics
        public double TotalPnL { get; protected set; }
        public double DailyPnL { get; protected set; }
        public int TotalTrades { get; protected set; }
        public int WinningTrades { get; protected set; }
        public double WinRate => TotalTrades > 0 ? (double)WinningTrades / TotalTrades : 0;
        public double MaxDrawdown { get; protected set; }
        public double SharpeRatio { get; protected set; }
        
        // Risk Management
        public double MaxPositionSize { get; protected set; } = 1000;
        public double MaxDailyLoss { get; protected set; } = 500;
        public double RiskPerTrade { get; protected set; } = 0.02; // 2%
        
        // Configuration
        public Dictionary<string, object> Parameters { get; protected set; }
        
        #endregion

        #region Events
        
        public event EventHandler<AgentStatusChangedEventArgs>? StatusChanged;
        public event EventHandler<AgentLogEventArgs>? LogMessage;
        public event EventHandler<TradeSignalEventArgs>? TradeSignal;
        public event EventHandler<AgentPerformanceEventArgs>? PerformanceUpdate;
        
        #endregion

        #region Private Fields
        
        private CancellationTokenSource? _cancellationTokenSource;
        private Task? _mainTask;
        private readonly object _lockObject = new object();
        private List<string> _logHistory = new List<string>();
        
        #endregion

        #region Constructor
        
        protected BaseAgent(string name, string description, AgentType type)
        {
            AgentId = Guid.NewGuid().ToString();
            Name = name;
            Description = description;
            Type = type;
            Status = AgentStatus.Created;
            CreatedAt = DateTime.UtcNow;
            LastActiveAt = DateTime.UtcNow;
            Parameters = new Dictionary<string, object>();
            
            InitializeDefaultParameters();
        }
        
        #endregion

        #region Public Methods
        
        /// <summary>
        /// Start the agent
        /// </summary>
        public virtual async Task StartAsync()
        {
            lock (_lockObject)
            {
                if (Status == AgentStatus.Running)
                {
                    Log("Agent is already running", LogLevel.Warning);
                    return;
                }

                _cancellationTokenSource = new CancellationTokenSource();
                Status = AgentStatus.Starting;
            }

            OnStatusChanged();
            Log($"Starting {Name}...", LogLevel.Info);

            try
            {
                await OnStartAsync();
                
                _mainTask = Task.Run(async () => await MainLoop(_cancellationTokenSource.Token));
                
                Status = AgentStatus.Running;
                OnStatusChanged();
                Log($"{Name} started successfully", LogLevel.Info);
            }
            catch (Exception ex)
            {
                Status = AgentStatus.Error;
                OnStatusChanged();
                Log($"Failed to start {Name}: {ex.Message}", LogLevel.Error);
                throw;
            }
        }

        /// <summary>
        /// Stop the agent
        /// </summary>
        public virtual async Task StopAsync()
        {
            lock (_lockObject)
            {
                if (Status != AgentStatus.Running)
                {
                    Log("Agent is not running", LogLevel.Warning);
                    return;
                }

                Status = AgentStatus.Stopping;
            }

            OnStatusChanged();
            Log($"Stopping {Name}...", LogLevel.Info);

            try
            {
                _cancellationTokenSource?.Cancel();
                
                if (_mainTask != null)
                {
                    await _mainTask;
                }
                
                await OnStopAsync();
                
                Status = AgentStatus.Stopped;
                OnStatusChanged();
                Log($"{Name} stopped successfully", LogLevel.Info);
            }
            catch (Exception ex)
            {
                Status = AgentStatus.Error;
                OnStatusChanged();
                Log($"Error stopping {Name}: {ex.Message}", LogLevel.Error);
                throw;
            }
        }

        /// <summary>
        /// Pause the agent
        /// </summary>
        public virtual async Task PauseAsync()
        {
            if (Status == AgentStatus.Running)
            {
                Status = AgentStatus.Paused;
                OnStatusChanged();
                await OnPauseAsync();
                Log($"{Name} paused", LogLevel.Info);
            }
        }

        /// <summary>
        /// Resume the agent
        /// </summary>
        public virtual async Task ResumeAsync()
        {
            if (Status == AgentStatus.Paused)
            {
                Status = AgentStatus.Running;
                OnStatusChanged();
                await OnResumeAsync();
                Log($"{Name} resumed", LogLevel.Info);
            }
        }

        /// <summary>
        /// Update agent configuration
        /// </summary>
        public virtual void UpdateParameters(Dictionary<string, object> newParameters)
        {
            foreach (var param in newParameters)
            {
                Parameters[param.Key] = param.Value;
            }
            
            OnParametersUpdated();
            Log($"Parameters updated for {Name}", LogLevel.Info);
        }

        /// <summary>
        /// Get agent status summary
        /// </summary>
        public virtual AgentStatusSummary GetStatusSummary()
        {
            return new AgentStatusSummary
            {
                AgentId = AgentId,
                Name = Name,
                Status = Status,
                Type = Type,
                TotalPnL = TotalPnL,
                DailyPnL = DailyPnL,
                WinRate = WinRate,
                TotalTrades = TotalTrades,
                LastActiveAt = LastActiveAt,
                SharpeRatio = SharpeRatio
            };
        }

        #endregion

        #region Protected Methods

        /// <summary>
        /// Log a message
        /// </summary>
        protected void Log(string message, LogLevel level = LogLevel.Info)
        {
            var logEntry = $"[{DateTime.Now:HH:mm:ss}] [{Name}] {message}";
            _logHistory.Add(logEntry);
            
            // Keep only last 100 log entries
            if (_logHistory.Count > 100)
            {
                _logHistory.RemoveAt(0);
            }
            
            LastActiveAt = DateTime.UtcNow;
            OnLogMessage(new AgentLogEventArgs(AgentId, Name, message, level));
        }

        /// <summary>
        /// Send a trade signal
        /// </summary>
        protected void SendTradeSignal(string symbol, TradeAction action, double price, double quantity, string reason)
        {
            var signal = new TradeSignal
            {
                AgentId = AgentId,
                AgentName = Name,
                Symbol = symbol,
                Action = action,
                Price = price,
                Quantity = quantity,
                Timestamp = DateTime.UtcNow,
                Reason = reason
            };

            OnTradeSignal(new TradeSignalEventArgs(signal));
            Log($"Trade Signal: {action} {quantity} {symbol} @ {price:C} - {reason}", LogLevel.Info);
        }

        /// <summary>
        /// Update performance metrics
        /// </summary>
        protected void UpdatePerformance(double pnl, bool isWinningTrade = true)
        {
            TotalPnL += pnl;
            DailyPnL += pnl;
            TotalTrades++;
            
            if (isWinningTrade && pnl > 0)
            {
                WinningTrades++;
            }

            // Calculate max drawdown and Sharpe ratio (simplified)
            if (pnl < 0 && Math.Abs(pnl) > MaxDrawdown)
            {
                MaxDrawdown = Math.Abs(pnl);
            }

            OnPerformanceUpdate(new AgentPerformanceEventArgs(AgentId, TotalPnL, DailyPnL, WinRate, TotalTrades));
            Log($"Performance Update: Total P&L: {TotalPnL:C}, Daily: {DailyPnL:C}, Win Rate: {WinRate:P1}", LogLevel.Info);
        }

        #endregion

        #region Abstract Methods

        /// <summary>
        /// Initialize agent-specific default parameters
        /// </summary>
        protected abstract void InitializeDefaultParameters();

        /// <summary>
        /// Agent-specific startup logic
        /// </summary>
        protected abstract Task OnStartAsync();

        /// <summary>
        /// Agent-specific shutdown logic
        /// </summary>
        protected abstract Task OnStopAsync();

        /// <summary>
        /// Main agent execution loop
        /// </summary>
        protected abstract Task MainLoop(CancellationToken cancellationToken);

        #endregion

        #region Virtual Methods

        /// <summary>
        /// Agent-specific pause logic
        /// </summary>
        protected virtual Task OnPauseAsync() => Task.CompletedTask;

        /// <summary>
        /// Agent-specific resume logic
        /// </summary>
        protected virtual Task OnResumeAsync() => Task.CompletedTask;

        /// <summary>
        /// Handle parameter updates
        /// </summary>
        protected virtual void OnParametersUpdated() { }

        #endregion

        #region Event Handlers

        protected virtual void OnStatusChanged()
        {
            StatusChanged?.Invoke(this, new AgentStatusChangedEventArgs(AgentId, Status));
        }

        protected virtual void OnLogMessage(AgentLogEventArgs args)
        {
            LogMessage?.Invoke(this, args);
        }

        protected virtual void OnTradeSignal(TradeSignalEventArgs args)
        {
            TradeSignal?.Invoke(this, args);
        }

        protected virtual void OnPerformanceUpdate(AgentPerformanceEventArgs args)
        {
            PerformanceUpdate?.Invoke(this, args);
        }

        #endregion

        #region IDisposable Implementation

        private bool _disposed = false;

        /// <summary>
        /// Dispose of resources
        /// </summary>
        public void Dispose()
        {
            Dispose(true);
            GC.SuppressFinalize(this);
        }

        /// <summary>
        /// Protected dispose method
        /// </summary>
        protected virtual void Dispose(bool disposing)
        {
            if (!_disposed)
            {
                if (disposing)
                {
                    // Dispose managed resources
                    try
                    {
                        if (Status == AgentStatus.Running)
                        {
                            StopAsync().Wait(5000); // Wait up to 5 seconds
                        }
                    }
                    catch { /* Ignore errors during disposal */ }

                    _cancellationTokenSource?.Dispose();
                    _mainTask?.Dispose();
                }
                _disposed = true;
            }
        }

        /// <summary>
        /// Finalizer
        /// </summary>
        ~BaseAgent()
        {
            Dispose(false);
        }

        #endregion
    }
}
