using System;

namespace NovaSignal.Agents.Core
{
    /// <summary>
    /// Agent status enumeration
    /// </summary>
    public enum AgentStatus
    {
        Created,
        Starting,
        Running,
        Paused,
        Stopping,
        Stopped,
        Error,
        Disconnected
    }

    /// <summary>
    /// Agent type enumeration
    /// </summary>
    public enum AgentType
    {
        Strategy,      // Trading strategy agents
        Risk,          // Risk management agents
        Intelligence,  // Market intelligence/analysis agents
        Execution,     // Order execution agents
        Monitor,       // System monitoring agents
        Supervisor     // Supervisor/coordinator agents
    }

    /// <summary>
    /// Trade action enumeration
    /// </summary>
    public enum TradeAction
    {
        Buy,
        Sell,
        Hold,
        Close,
        ReducePosition,
        IncreasePosition
    }

    /// <summary>
    /// Log level enumeration
    /// </summary>
    public enum LogLevel
    {
        Debug,
        Info,
        Warning,
        Error,
        Critical
    }

    /// <summary>
    /// Trade signal data structure
    /// </summary>
    public class TradeSignal
    {
        public string AgentId { get; set; } = string.Empty;
        public string AgentName { get; set; } = string.Empty;
        public string Symbol { get; set; } = string.Empty;
        public TradeAction Action { get; set; }
        public double Price { get; set; }
        public double Quantity { get; set; }
        public DateTime Timestamp { get; set; }
        public string Reason { get; set; } = string.Empty;
        public double Confidence { get; set; } = 1.0;
        public string? StopLoss { get; set; }
        public string? TakeProfit { get; set; }
    }

    /// <summary>
    /// Agent status summary
    /// </summary>
    public class AgentStatusSummary
    {
        public string AgentId { get; set; } = string.Empty;
        public string Name { get; set; } = string.Empty;
        public AgentStatus Status { get; set; }
        public AgentType Type { get; set; }
        public double TotalPnL { get; set; }
        public double DailyPnL { get; set; }
        public double WinRate { get; set; }
        public int TotalTrades { get; set; }
        public DateTime LastActiveAt { get; set; }
        public double SharpeRatio { get; set; }
    }

    /// <summary>
    /// Event arguments for agent status changes
    /// </summary>
    public class AgentStatusChangedEventArgs : EventArgs
    {
        public string AgentId { get; }
        public AgentStatus NewStatus { get; }

        public AgentStatusChangedEventArgs(string agentId, AgentStatus newStatus)
        {
            AgentId = agentId;
            NewStatus = newStatus;
        }
    }

    /// <summary>
    /// Event arguments for agent log messages
    /// </summary>
    public class AgentLogEventArgs : EventArgs
    {
        public string AgentId { get; }
        public string AgentName { get; }
        public string Message { get; }
        public LogLevel Level { get; }
        public DateTime Timestamp { get; }

        public AgentLogEventArgs(string agentId, string agentName, string message, LogLevel level)
        {
            AgentId = agentId;
            AgentName = agentName;
            Message = message;
            Level = level;
            Timestamp = DateTime.UtcNow;
        }
    }

    /// <summary>
    /// Event arguments for trade signals
    /// </summary>
    public class TradeSignalEventArgs : EventArgs
    {
        public TradeSignal Signal { get; }

        public TradeSignalEventArgs(TradeSignal signal)
        {
            Signal = signal;
        }
    }

    /// <summary>
    /// Event arguments for agent performance updates
    /// </summary>
    public class AgentPerformanceEventArgs : EventArgs
    {
        public string AgentId { get; }
        public double TotalPnL { get; }
        public double DailyPnL { get; }
        public double WinRate { get; }
        public int TotalTrades { get; }
        public DateTime Timestamp { get; }

        public AgentPerformanceEventArgs(string agentId, double totalPnL, double dailyPnL, double winRate, int totalTrades)
        {
            AgentId = agentId;
            TotalPnL = totalPnL;
            DailyPnL = dailyPnL;
            WinRate = winRate;
            TotalTrades = totalTrades;
            Timestamp = DateTime.UtcNow;
        }
    }
}
