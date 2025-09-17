using System;
using System.Collections.Generic;
using NovaSignal.Agents.Core;
using NovaSignal.Agents.Strategies;
using NovaSignal.Agents.Intelligence;
using NovaSignal.Agents.Supervisors;
using NovaSignal.Agents.Monitors;
using NovaSignal.Agents.Risk;

namespace NovaSignal.Agents.Core
{
    /// <summary>
    /// Factory for creating and managing all NovaAgent types
    /// </summary>
    public static class AgentFactory
    {
        #region Agent Type Definitions

        /// <summary>
        /// Available agent types and their metadata
        /// </summary>
        public static readonly Dictionary<string, AgentTypeInfo> AvailableAgents = new Dictionary<string, AgentTypeInfo>
        {
            // Strategy Agents
            ["MovingAverage"] = new AgentTypeInfo
            {
                Type = typeof(MovingAverageAgent),
                Category = AgentType.Strategy,
                Name = "Moving Average Agent",
                Description = "Dual moving average crossover strategy for trend following",
                DefaultSymbol = "AAPL",
                Complexity = AgentComplexity.Basic,
                RecommendedFor = new[] { "Trending markets", "Long-term positions", "Beginners" }
            },
            
            ["RSI"] = new AgentTypeInfo
            {
                Type = typeof(RSIAgent),
                Category = AgentType.Strategy,
                Name = "RSI Overbought/Oversold Agent",
                Description = "Mean reversion strategy using RSI overbought/oversold levels",
                DefaultSymbol = "BTCUSDT",
                Complexity = AgentComplexity.Intermediate,
                RecommendedFor = new[] { "Range-bound markets", "Mean reversion", "Short-term trades" }
            },
            
            ["BollingerBands"] = new AgentTypeInfo
            {
                Type = typeof(BollingerBandsAgent),
                Category = AgentType.Strategy,
                Name = "Bollinger Bands Squeeze Agent",
                Description = "Volatility breakout strategy based on Bollinger Band patterns",
                DefaultSymbol = "ETHUSDT",
                Complexity = AgentComplexity.Intermediate,
                RecommendedFor = new[] { "Volatility trading", "Breakout patterns", "Squeeze detection" }
            },
            
            ["MACD"] = new AgentTypeInfo
            {
                Type = typeof(MACDAgent),
                Category = AgentType.Strategy,
                Name = "MACD Divergence Agent",
                Description = "Momentum strategy with MACD crossovers and divergence detection",
                DefaultSymbol = "AAPL",
                Complexity = AgentComplexity.Advanced,
                RecommendedFor = new[] { "Momentum trading", "Divergence signals", "Technical analysis" }
            },

            // Intelligence Agents
            ["NewsSentiment"] = new AgentTypeInfo
            {
                Type = typeof(NewsSentimentAgent),
                Category = AgentType.Intelligence,
                Name = "News Sentiment Agent",
                Description = "Real-time news sentiment analysis and market impact assessment",
                DefaultSymbol = "BTCUSDT",
                Complexity = AgentComplexity.Advanced,
                RecommendedFor = new[] { "Fundamental analysis", "Event-driven trading", "Market intelligence" }
            },

            // Supervisor Agents
            ["StrategyCoordinator"] = new AgentTypeInfo
            {
                Type = typeof(StrategyCoordinatorAgent),
                Category = AgentType.Supervisor,
                Name = "Strategy Coordinator Agent",
                Description = "Multi-agent orchestration and signal consensus management",
                DefaultSymbol = "ANY",
                Complexity = AgentComplexity.Expert,
                RecommendedFor = new[] { "Portfolio management", "Signal filtering", "Risk distribution" }
            },

            // Monitor Agents
            ["PerformanceAnalytics"] = new AgentTypeInfo
            {
                Type = typeof(PerformanceAnalyticsAgent),
                Category = AgentType.Monitor,
                Name = "Performance Analytics Agent",
                Description = "Advanced performance tracking and strategy analysis",
                DefaultSymbol = "ALL",
                Complexity = AgentComplexity.Basic,
                RecommendedFor = new[] { "Performance monitoring", "Risk management", "Strategy optimization" }
            },

            // Risk Management Agents
            ["RiskManager"] = new AgentTypeInfo
            {
                Type = typeof(RiskManagerAgent),
                Category = AgentType.Risk,
                Name = "Risk Manager Agent",
                Description = "Portfolio-wide risk management and stop-loss enforcement",
                DefaultSymbol = "ALL",
                Complexity = AgentComplexity.Basic,
                RecommendedFor = new[] { "Risk control", "Position sizing", "Drawdown protection" }
            }
        };

        #endregion

        #region Factory Methods

        /// <summary>
        /// Create an agent by type key
        /// </summary>
        public static BaseAgent CreateAgent(string agentTypeKey)
        {
            if (!AvailableAgents.TryGetValue(agentTypeKey, out var agentInfo))
            {
                throw new ArgumentException($"Unknown agent type: {agentTypeKey}");
            }

            var agent = (BaseAgent)Activator.CreateInstance(agentInfo.Type);
            
            // Apply default configuration if needed
            if (!string.IsNullOrEmpty(agentInfo.DefaultSymbol) && agentInfo.DefaultSymbol != "ANY" && agentInfo.DefaultSymbol != "ALL")
            {
                agent.UpdateParameters(new Dictionary<string, object> { ["Symbol"] = agentInfo.DefaultSymbol });
            }

            return agent;
        }

        /// <summary>
        /// Create agent with custom configuration
        /// </summary>
        public static BaseAgent CreateAgent(string agentTypeKey, Dictionary<string, object> customParameters)
        {
            var agent = CreateAgent(agentTypeKey);
            
            if (customParameters != null && customParameters.Count > 0)
            {
                agent.UpdateParameters(customParameters);
            }

            return agent;
        }

        /// <summary>
        /// Create a complete trading system with multiple agents
        /// </summary>
        public static List<BaseAgent> CreateTradingSystem(TradingSystemProfile profile)
        {
            var agents = new List<BaseAgent>();

            switch (profile)
            {
                case TradingSystemProfile.Conservative:
                    agents.Add(CreateAgent("MovingAverage", new Dictionary<string, object> { ["FastPeriod"] = 20, ["SlowPeriod"] = 50 }));
                    agents.Add(CreateAgent("RSI", new Dictionary<string, object> { ["OverboughtLevel"] = 75.0, ["OversoldLevel"] = 25.0 }));
                    agents.Add(CreateAgent("RiskManager"));
                    agents.Add(CreateAgent("PerformanceAnalytics"));
                    break;

                case TradingSystemProfile.Aggressive:
                    agents.Add(CreateAgent("RSI", new Dictionary<string, object> { ["OverboughtLevel"] = 65.0, ["OversoldLevel"] = 35.0 }));
                    agents.Add(CreateAgent("MACD", new Dictionary<string, object> { ["EnableDivergence"] = true }));
                    agents.Add(CreateAgent("BollingerBands"));
                    agents.Add(CreateAgent("StrategyCoordinator"));
                    agents.Add(CreateAgent("PerformanceAnalytics"));
                    break;

                case TradingSystemProfile.Professional:
                    agents.Add(CreateAgent("MovingAverage"));
                    agents.Add(CreateAgent("RSI"));
                    agents.Add(CreateAgent("MACD"));
                    agents.Add(CreateAgent("BollingerBands"));
                    agents.Add(CreateAgent("NewsSentiment", new Dictionary<string, object> { ["EnableTradingSignals"] = false }));
                    agents.Add(CreateAgent("StrategyCoordinator"));
                    agents.Add(CreateAgent("RiskManager"));
                    agents.Add(CreateAgent("PerformanceAnalytics"));
                    break;

                case TradingSystemProfile.Research:
                    agents.Add(CreateAgent("NewsSentiment"));
                    agents.Add(CreateAgent("PerformanceAnalytics", new Dictionary<string, object> { ["AnalysisWindowHours"] = 168 })); // 7 days
                    break;

                case TradingSystemProfile.Custom:
                default:
                    // User will add agents manually
                    break;
            }

            return agents;
        }

        /// <summary>
        /// Get agent recommendations based on market conditions
        /// </summary>
        public static List<string> GetAgentRecommendations(MarketCondition condition)
        {
            return condition switch
            {
                MarketCondition.Trending => new List<string> { "MovingAverage", "MACD", "StrategyCoordinator" },
                MarketCondition.RangeBound => new List<string> { "RSI", "BollingerBands", "RiskManager" },
                MarketCondition.HighVolatility => new List<string> { "BollingerBands", "RiskManager", "PerformanceAnalytics" },
                MarketCondition.LowVolatility => new List<string> { "RSI", "MovingAverage", "NewsSentiment" },
                MarketCondition.NewsEvent => new List<string> { "NewsSentiment", "RiskManager", "PerformanceAnalytics" },
                MarketCondition.Uncertain => new List<string> { "PerformanceAnalytics", "RiskManager" },
                _ => new List<string> { "MovingAverage", "RSI", "RiskManager", "PerformanceAnalytics" }
            };
        }

        /// <summary>
        /// Validate agent configuration
        /// </summary>
        public static ValidationResult ValidateAgentConfiguration(string agentTypeKey, Dictionary<string, object> parameters)
        {
            var result = new ValidationResult { IsValid = true };

            if (!AvailableAgents.ContainsKey(agentTypeKey))
            {
                result.IsValid = false;
                result.Errors.Add($"Unknown agent type: {agentTypeKey}");
                return result;
            }

            var agentInfo = AvailableAgents[agentTypeKey];

            // Validate based on agent type
            switch (agentTypeKey)
            {
                case "MovingAverage":
                    result = ValidateMovingAverageParameters(parameters);
                    break;
                case "RSI":
                    result = ValidateRSIParameters(parameters);
                    break;
                case "BollingerBands":
                    result = ValidateBollingerBandsParameters(parameters);
                    break;
                case "MACD":
                    result = ValidateMACDParameters(parameters);
                    break;
                // Add more validations as needed
            }

            return result;
        }

        #endregion

        #region Validation Methods

        private static ValidationResult ValidateMovingAverageParameters(Dictionary<string, object> parameters)
        {
            var result = new ValidationResult { IsValid = true };

            if (parameters.TryGetValue("FastPeriod", out var fastObj) && parameters.TryGetValue("SlowPeriod", out var slowObj))
            {
                var fast = Convert.ToInt32(fastObj);
                var slow = Convert.ToInt32(slowObj);

                if (fast >= slow)
                {
                    result.IsValid = false;
                    result.Errors.Add("Fast period must be less than slow period");
                }

                if (fast < 1 || slow < 1)
                {
                    result.IsValid = false;
                    result.Errors.Add("Periods must be greater than 0");
                }
            }

            return result;
        }

        private static ValidationResult ValidateRSIParameters(Dictionary<string, object> parameters)
        {
            var result = new ValidationResult { IsValid = true };

            if (parameters.TryGetValue("OverboughtLevel", out var obObj) && parameters.TryGetValue("OversoldLevel", out var osObj))
            {
                var overbought = Convert.ToDouble(obObj);
                var oversold = Convert.ToDouble(osObj);

                if (overbought <= oversold)
                {
                    result.IsValid = false;
                    result.Errors.Add("Overbought level must be greater than oversold level");
                }

                if (overbought > 100 || oversold < 0)
                {
                    result.IsValid = false;
                    result.Errors.Add("RSI levels must be between 0 and 100");
                }
            }

            return result;
        }

        private static ValidationResult ValidateBollingerBandsParameters(Dictionary<string, object> parameters)
        {
            var result = new ValidationResult { IsValid = true };

            if (parameters.TryGetValue("StandardDeviations", out var stdObj))
            {
                var std = Convert.ToDouble(stdObj);
                if (std <= 0)
                {
                    result.IsValid = false;
                    result.Errors.Add("Standard deviations must be greater than 0");
                }
            }

            return result;
        }

        private static ValidationResult ValidateMACDParameters(Dictionary<string, object> parameters)
        {
            var result = new ValidationResult { IsValid = true };

            if (parameters.TryGetValue("FastPeriod", out var fastObj) && 
                parameters.TryGetValue("SlowPeriod", out var slowObj) &&
                parameters.TryGetValue("SignalPeriod", out var signalObj))
            {
                var fast = Convert.ToInt32(fastObj);
                var slow = Convert.ToInt32(slowObj);
                var signal = Convert.ToInt32(signalObj);

                if (fast >= slow)
                {
                    result.IsValid = false;
                    result.Errors.Add("MACD fast period must be less than slow period");
                }

                if (fast < 1 || slow < 1 || signal < 1)
                {
                    result.IsValid = false;
                    result.Errors.Add("All MACD periods must be greater than 0");
                }
            }

            return result;
        }

        #endregion

        #region Helper Methods

        /// <summary>
        /// Get agents by category
        /// </summary>
        public static List<string> GetAgentsByCategory(AgentType category)
        {
            var agents = new List<string>();
            foreach (var kvp in AvailableAgents)
            {
                if (kvp.Value.Category == category)
                {
                    agents.Add(kvp.Key);
                }
            }
            return agents;
        }

        /// <summary>
        /// Get agent information
        /// </summary>
        public static AgentTypeInfo GetAgentInfo(string agentTypeKey)
        {
            return AvailableAgents.TryGetValue(agentTypeKey, out var info) ? info : null;
        }

        /// <summary>
        /// Get all available agent keys
        /// </summary>
        public static List<string> GetAllAgentTypes()
        {
            return new List<string>(AvailableAgents.Keys);
        }

        #endregion
    }

    #region Supporting Classes and Enums

    /// <summary>
    /// Agent type information
    /// </summary>
    public class AgentTypeInfo
    {
        public Type Type { get; set; }
        public AgentType Category { get; set; }
        public string Name { get; set; } = string.Empty;
        public string Description { get; set; } = string.Empty;
        public string DefaultSymbol { get; set; } = string.Empty;
        public AgentComplexity Complexity { get; set; }
        public string[] RecommendedFor { get; set; } = Array.Empty<string>();
    }

    /// <summary>
    /// Agent complexity levels
    /// </summary>
    public enum AgentComplexity
    {
        Basic,
        Intermediate,
        Advanced,
        Expert
    }

    /// <summary>
    /// Trading system profiles
    /// </summary>
    public enum TradingSystemProfile
    {
        Conservative,
        Aggressive,
        Professional,
        Research,
        Custom
    }

    /// <summary>
    /// Market conditions for agent recommendations
    /// </summary>
    public enum MarketCondition
    {
        Trending,
        RangeBound,
        HighVolatility,
        LowVolatility,
        NewsEvent,
        Uncertain
    }

    /// <summary>
    /// Configuration validation result
    /// </summary>
    public class ValidationResult
    {
        public bool IsValid { get; set; }
        public List<string> Errors { get; set; } = new List<string>();
        public List<string> Warnings { get; set; } = new List<string>();
    }

    #endregion
}
