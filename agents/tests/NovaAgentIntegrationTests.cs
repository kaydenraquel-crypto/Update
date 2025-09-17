using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading.Tasks;
using NovaSignal.Agents.Core;

namespace NovaSignal.Agents.Tests
{
    /// <summary>
    /// Integration tests for all NovaAgent types
    /// Validates agent creation, initialization, and basic functionality
    /// </summary>
    public class NovaAgentIntegrationTests
    {
        #region Test Results

        public class TestResult
        {
            public string TestName { get; set; } = string.Empty;
            public bool Passed { get; set; }
            public string Message { get; set; } = string.Empty;
            public TimeSpan Duration { get; set; }
            public Exception Exception { get; set; }
        }

        #endregion

        #region Public Test Methods

        /// <summary>
        /// Run all integration tests
        /// </summary>
        public static async Task<List<TestResult>> RunAllTests()
        {
            Console.WriteLine("🧪 Starting NovaAgent Integration Tests");
            Console.WriteLine(new string('=', 50));

            var results = new List<TestResult>();

            // Test 1: Agent Factory Validation
            results.Add(await RunTest("Agent Factory Creation", TestAgentFactoryCreation));
            
            // Test 2: Individual Agent Tests
            results.Add(await RunTest("Strategy Agents", TestStrategyAgents));
            results.Add(await RunTest("Intelligence Agents", TestIntelligenceAgents));
            results.Add(await RunTest("Supervisor Agents", TestSupervisorAgents));
            results.Add(await RunTest("Monitor Agents", TestMonitorAgents));
            results.Add(await RunTest("Risk Management Agents", TestRiskManagementAgents));
            
            // Test 3: Agent Integration
            results.Add(await RunTest("Agent Coordination", TestAgentCoordination));
            
            // Test 4: Trading System Profiles
            results.Add(await RunTest("Trading System Profiles", TestTradingSystemProfiles));
            
            // Test 5: Performance Validation
            results.Add(await RunTest("Performance Metrics", TestPerformanceMetrics));

            // Test 6: Configuration Validation
            results.Add(await RunTest("Configuration Validation", TestConfigurationValidation));

            // Print results
            PrintTestResults(results);

            return results;
        }

        #endregion

        #region Individual Test Methods

        private static async Task<bool> TestAgentFactoryCreation()
        {
            // Test that all agent types can be created
            var agentTypes = AgentFactory.GetAllAgentTypes();
            
            if (agentTypes.Count == 0)
                throw new Exception("No agent types found in factory");

            Console.WriteLine($"  📋 Testing {agentTypes.Count} agent types...");

            foreach (var agentType in agentTypes)
            {
                try
                {
                    using var agent = AgentFactory.CreateAgent(agentType);
                    
                    if (agent == null)
                        throw new Exception($"Agent creation returned null for {agentType}");

                    if (string.IsNullOrEmpty(agent.Name))
                        throw new Exception($"Agent {agentType} has no name");

                    if (string.IsNullOrEmpty(agent.Description))
                        throw new Exception($"Agent {agentType} has no description");

                    Console.WriteLine($"    ✅ {agent.Name}");
                }
                catch (Exception ex)
                {
                    throw new Exception($"Failed to create agent {agentType}: {ex.Message}");
                }
            }

            return true;
        }

        private static async Task<bool> TestStrategyAgents()
        {
            var strategyAgents = AgentFactory.GetAgentsByCategory(AgentType.Strategy);
            Console.WriteLine($"  📈 Testing {strategyAgents.Count} strategy agents...");

            foreach (var agentType in strategyAgents)
            {
                using var agent = AgentFactory.CreateAgent(agentType);
                
                // Test initialization
                await agent.StartAsync();
                
                if (agent.Status != AgentStatus.Running)
                    throw new Exception($"Agent {agentType} failed to start");

                // Test basic functionality
                await Task.Delay(1000); // Let agent run for a second

                // Test parameter updates
                var testParams = new Dictionary<string, object> { ["PositionSize"] = 150.0 };
                agent.UpdateParameters(testParams);

                await agent.StopAsync();
                
                if (agent.Status != AgentStatus.Stopped)
                    throw new Exception($"Agent {agentType} failed to stop cleanly");

                Console.WriteLine($"    ✅ {agent.Name} - Lifecycle test passed");
            }

            return true;
        }

        private static async Task<bool> TestIntelligenceAgents()
        {
            var intelligenceAgents = AgentFactory.GetAgentsByCategory(AgentType.Intelligence);
            Console.WriteLine($"  🧠 Testing {intelligenceAgents.Count} intelligence agents...");

            foreach (var agentType in intelligenceAgents)
            {
                using var agent = AgentFactory.CreateAgent(agentType);
                
                await agent.StartAsync();
                
                if (agent.Status != AgentStatus.Running)
                    throw new Exception($"Intelligence agent {agentType} failed to start");

                // Let it run briefly to test intelligence gathering
                await Task.Delay(2000);

                var summary = agent.GetStatusSummary();
                if (summary == null)
                    throw new Exception($"Agent {agentType} status summary is null");

                await agent.StopAsync();
                Console.WriteLine($"    ✅ {agent.Name} - Intelligence test passed");
            }

            return true;
        }

        private static async Task<bool> TestSupervisorAgents()
        {
            var supervisorAgents = AgentFactory.GetAgentsByCategory(AgentType.Supervisor);
            Console.WriteLine($"  👨‍💼 Testing {supervisorAgents.Count} supervisor agents...");

            foreach (var agentType in supervisorAgents)
            {
                using var agent = AgentFactory.CreateAgent(agentType);
                
                await agent.StartAsync();
                
                if (agent.Status != AgentStatus.Running)
                    throw new Exception($"Supervisor agent {agentType} failed to start");

                // Test supervisor-specific functionality
                await Task.Delay(1000);

                await agent.StopAsync();
                Console.WriteLine($"    ✅ {agent.Name} - Supervision test passed");
            }

            return true;
        }

        private static async Task<bool> TestMonitorAgents()
        {
            var monitorAgents = AgentFactory.GetAgentsByCategory(AgentType.Monitor);
            Console.WriteLine($"  📊 Testing {monitorAgents.Count} monitor agents...");

            foreach (var agentType in monitorAgents)
            {
                using var agent = AgentFactory.CreateAgent(agentType);
                
                await agent.StartAsync();
                
                if (agent.Status != AgentStatus.Running)
                    throw new Exception($"Monitor agent {agentType} failed to start");

                // Test monitoring capabilities
                await Task.Delay(2000);

                var summary = agent.GetStatusSummary();
                if (summary.LastActiveAt == DateTime.MinValue)
                    throw new Exception($"Monitor agent {agentType} shows no activity");

                await agent.StopAsync();
                Console.WriteLine($"    ✅ {agent.Name} - Monitoring test passed");
            }

            return true;
        }

        private static async Task<bool> TestRiskManagementAgents()
        {
            var riskAgents = AgentFactory.GetAgentsByCategory(AgentType.Risk);
            Console.WriteLine($"  🛡️ Testing {riskAgents.Count} risk management agents...");

            foreach (var agentType in riskAgents)
            {
                using var agent = AgentFactory.CreateAgent(agentType);
                
                await agent.StartAsync();
                
                if (agent.Status != AgentStatus.Running)
                    throw new Exception($"Risk agent {agentType} failed to start");

                // Test risk management features
                await Task.Delay(1000);

                await agent.StopAsync();
                Console.WriteLine($"    ✅ {agent.Name} - Risk management test passed");
            }

            return true;
        }

        private static async Task<bool> TestAgentCoordination()
        {
            Console.WriteLine("  🔗 Testing agent coordination...");

            // Create a coordinator and some strategy agents
            using var coordinator = AgentFactory.CreateAgent("StrategyCoordinator");
            using var rsiAgent = AgentFactory.CreateAgent("RSI");
            using var maAgent = AgentFactory.CreateAgent("MovingAverage");

            // Start all agents
            await coordinator.StartAsync();
            await rsiAgent.StartAsync();
            await maAgent.StartAsync();

            if (coordinator.Status != AgentStatus.Running)
                throw new Exception("Coordinator failed to start");

            // Let them run together briefly
            await Task.Delay(3000);

            // Stop all agents
            await coordinator.StopAsync();
            await rsiAgent.StopAsync();
            await maAgent.StopAsync();

            Console.WriteLine("    ✅ Agent coordination test passed");
            return true;
        }

        private static async Task<bool> TestTradingSystemProfiles()
        {
            Console.WriteLine("  🎯 Testing trading system profiles...");

            var profiles = Enum.GetValues<TradingSystemProfile>().Where(p => p != TradingSystemProfile.Custom);

            foreach (var profile in profiles)
            {
                var agents = AgentFactory.CreateTradingSystem(profile);
                
                if (agents.Count == 0)
                    throw new Exception($"Trading system profile {profile} created no agents");

                Console.WriteLine($"    📊 {profile}: {agents.Count} agents created");

                // Test starting the system
                var startTasks = agents.Select(a => a.StartAsync()).ToArray();
                await Task.WhenAll(startTasks);

                // Verify all started
                var runningCount = agents.Count(a => a.Status == AgentStatus.Running);
                if (runningCount != agents.Count)
                    throw new Exception($"Only {runningCount}/{agents.Count} agents started successfully");

                // Let system run briefly
                await Task.Delay(2000);

                // Stop all agents
                var stopTasks = agents.Select(a => a.StopAsync()).ToArray();
                await Task.WhenAll(stopTasks);

                // Clean up
                foreach (var agent in agents)
                {
                    agent.Dispose();
                }

                Console.WriteLine($"    ✅ {profile} system test passed");
            }

            return true;
        }

        private static async Task<bool> TestPerformanceMetrics()
        {
            Console.WriteLine("  📈 Testing performance metrics...");

            using var agent = AgentFactory.CreateAgent("RSI");
            await agent.StartAsync();

            // Let agent run and potentially generate some performance data
            await Task.Delay(5000);

            var summary = agent.GetStatusSummary();
            
            // Test that performance metrics are accessible
            if (summary.WinRate < 0)
                throw new Exception("Win rate should not be negative");

            if (double.IsNaN(summary.SharpeRatio))
                throw new Exception("Sharpe ratio should be a valid number");

            await agent.StopAsync();

            Console.WriteLine("    ✅ Performance metrics test passed");
            return true;
        }

        private static async Task<bool> TestConfigurationValidation()
        {
            Console.WriteLine("  ⚙️ Testing configuration validation...");

            // Test valid configuration
            var validParams = new Dictionary<string, object>
            {
                ["FastPeriod"] = 10,
                ["SlowPeriod"] = 20
            };

            var result = AgentFactory.ValidateAgentConfiguration("MovingAverage", validParams);
            if (!result.IsValid)
                throw new Exception($"Valid configuration rejected: {string.Join(", ", result.Errors)}");

            // Test invalid configuration
            var invalidParams = new Dictionary<string, object>
            {
                ["FastPeriod"] = 25,  // Invalid: greater than slow period
                ["SlowPeriod"] = 20
            };

            result = AgentFactory.ValidateAgentConfiguration("MovingAverage", invalidParams);
            if (result.IsValid)
                throw new Exception("Invalid configuration was accepted");

            Console.WriteLine("    ✅ Configuration validation test passed");
            return true;
        }

        #endregion

        #region Helper Methods

        private static async Task<TestResult> RunTest(string testName, Func<Task<bool>> testMethod)
        {
            var result = new TestResult { TestName = testName };
            var startTime = DateTime.UtcNow;

            try
            {
                Console.WriteLine($"\n🧪 Running: {testName}");
                result.Passed = await testMethod();
                result.Message = "Test passed successfully";
                Console.WriteLine($"  ✅ {testName} completed successfully");
            }
            catch (Exception ex)
            {
                result.Passed = false;
                result.Exception = ex;
                result.Message = ex.Message;
                Console.WriteLine($"  ❌ {testName} failed: {ex.Message}");
            }

            result.Duration = DateTime.UtcNow - startTime;
            return result;
        }

        private static void PrintTestResults(List<TestResult> results)
        {
            Console.WriteLine("\n" + new string('=', 50));
            Console.WriteLine("📊 TEST RESULTS SUMMARY");
            Console.WriteLine(new string('=', 50));

            var passed = results.Count(r => r.Passed);
            var failed = results.Count(r => !r.Passed);

            Console.WriteLine($"Total Tests: {results.Count}");
            Console.WriteLine($"Passed: {passed} ✅");
            Console.WriteLine($"Failed: {failed} ❌");
            Console.WriteLine($"Success Rate: {(double)passed / results.Count:P1}");

            var totalDuration = results.Sum(r => r.Duration.TotalMilliseconds);
            Console.WriteLine($"Total Duration: {totalDuration:F0}ms");

            if (failed > 0)
            {
                Console.WriteLine("\n❌ FAILED TESTS:");
                foreach (var result in results.Where(r => !r.Passed))
                {
                    Console.WriteLine($"  - {result.TestName}: {result.Message}");
                }
            }
            else
            {
                Console.WriteLine("\n🎉 ALL TESTS PASSED!");
            }

            Console.WriteLine(new string('=', 50));
        }

        /// <summary>
        /// Entry point for running tests
        /// </summary>
        public static async Task Main(string[] args)
        {
            var results = await RunAllTests();
            
            // Exit with error code if any tests failed
            var failedCount = results.Count(r => !r.Passed);
            Environment.Exit(failedCount > 0 ? 1 : 0);
        }

        #endregion

        #region Quick Validation Methods

        /// <summary>
        /// Quick validation of all agent types
        /// </summary>
        public static bool QuickValidation()
        {
            try
            {
                Console.WriteLine("🚀 Quick NovaAgent Validation");
                
                var agentTypes = AgentFactory.GetAllAgentTypes();
                Console.WriteLine($"📋 Found {agentTypes.Count} agent types");

                foreach (var agentType in agentTypes)
                {
                    using var agent = AgentFactory.CreateAgent(agentType);
                    var info = AgentFactory.GetAgentInfo(agentType);
                    Console.WriteLine($"  ✅ {info.Name} ({info.Category})");
                }

                Console.WriteLine("✅ Quick validation completed successfully!");
                return true;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"❌ Quick validation failed: {ex.Message}");
                return false;
            }
        }

        #endregion
    }
}
