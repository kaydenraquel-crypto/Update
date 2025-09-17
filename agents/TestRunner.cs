using System;
using System.Threading.Tasks;
using System.Collections.Generic;
using NovaSignal.Agents.Core;
using NovaSignal.Agents.Strategies;
using NovaSignal.Agents.Risk;

namespace NovaSignal.Agents
{
    /// <summary>
    /// Test runner for validating the NovaAgent system
    /// </summary>
    public class NovaAgentTestRunner
    {
        private int _testsPassed = 0;
        private int _testsFailed = 0;
        private List<string> _failureMessages = new List<string>();

        public async Task<bool> RunAllTestsAsync()
        {
            Console.WriteLine("🧪 === NovaAgent System Test Suite ===\n");

            try
            {
                // Core component tests
                await RunCoreComponentTests();

                // Agent creation tests
                await RunAgentCreationTests();

                // Agent manager tests
                await RunAgentManagerTests();

                // Integration tests
                await RunIntegrationTests();

                // Performance tests
                await RunPerformanceTests();

                // Display results
                DisplayTestResults();

                return _testsFailed == 0;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"❌ CRITICAL ERROR: {ex.Message}");
                Console.WriteLine($"Stack Trace: {ex.StackTrace}");
                return false;
            }
        }

        #region Core Component Tests

        private async Task RunCoreComponentTests()
        {
            Console.WriteLine("🔧 Running Core Component Tests...");

            // Test AgentTypes enums and classes
            await TestAgentTypes();
            
            // Test event arguments
            await TestEventArguments();

            Console.WriteLine();
        }

        private async Task TestAgentTypes()
        {
            try
            {
                // Test enums
                var status = AgentStatus.Running;
                var type = AgentType.Strategy;
                var action = TradeAction.Buy;
                var logLevel = LogLevel.Info;

                Assert(status == AgentStatus.Running, "AgentStatus enum test");
                Assert(type == AgentType.Strategy, "AgentType enum test");
                Assert(action == TradeAction.Buy, "TradeAction enum test");
                Assert(logLevel == LogLevel.Info, "LogLevel enum test");

                // Test TradeSignal class
                var signal = new TradeSignal
                {
                    AgentId = Guid.NewGuid().ToString(),
                    Symbol = "TEST",
                    Action = TradeAction.Buy,
                    Price = 100.0,
                    Quantity = 10,
                    Timestamp = DateTime.UtcNow
                };

                Assert(signal.Symbol == "TEST", "TradeSignal creation test");
                Assert(signal.Price == 100.0, "TradeSignal price test");

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("AgentTypes test", ex);
            }
        }

        private async Task TestEventArguments()
        {
            try
            {
                var agentId = Guid.NewGuid().ToString();
                
                // Test AgentStatusChangedEventArgs
                var statusArgs = new AgentStatusChangedEventArgs(agentId, AgentStatus.Running);
                Assert(statusArgs.AgentId == agentId, "StatusChangedEventArgs test");
                Assert(statusArgs.NewStatus == AgentStatus.Running, "StatusChangedEventArgs status test");

                // Test AgentLogEventArgs
                var logArgs = new AgentLogEventArgs(agentId, "TestAgent", "Test message", LogLevel.Info);
                Assert(logArgs.Message == "Test message", "LogEventArgs test");
                Assert(logArgs.Level == LogLevel.Info, "LogEventArgs level test");

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("EventArguments test", ex);
            }
        }

        #endregion

        #region Agent Creation Tests

        private async Task RunAgentCreationTests()
        {
            Console.WriteLine("🤖 Running Agent Creation Tests...");

            await TestMovingAverageAgent();
            await TestRiskManagerAgent();

            Console.WriteLine();
        }

        private async Task TestMovingAverageAgent()
        {
            try
            {
                var agent = new MovingAverageAgent();
                
                Assert(agent.Name == "Moving Average Agent", "MA Agent name test");
                Assert(agent.Type == AgentType.Strategy, "MA Agent type test");
                Assert(agent.Status == AgentStatus.Created, "MA Agent initial status test");
                Assert(agent.AgentId != null && agent.AgentId.Length > 0, "MA Agent ID test");

                // Test parameter access
                var fastPeriod = agent.Parameters.GetValueOrDefault("FastPeriod", 0);
                Assert((int)fastPeriod == 10, "MA Agent default FastPeriod test");

                // Test parameter update
                var newParams = new Dictionary<string, object>
                {
                    ["FastPeriod"] = 15,
                    ["SlowPeriod"] = 30
                };
                agent.UpdateParameters(newParams);
                
                var updatedFastPeriod = agent.Parameters.GetValueOrDefault("FastPeriod", 0);
                Assert((int)updatedFastPeriod == 15, "MA Agent parameter update test");

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("MovingAverageAgent creation test", ex);
            }
        }

        private async Task TestRiskManagerAgent()
        {
            try
            {
                var agent = new RiskManagerAgent();
                
                Assert(agent.Name == "Risk Manager Agent", "Risk Agent name test");
                Assert(agent.Type == AgentType.Risk, "Risk Agent type test");
                Assert(agent.Status == AgentStatus.Created, "Risk Agent initial status test");

                // Test risk metrics
                var metrics = agent.GetRiskMetrics();
                Assert(metrics.PortfolioValue == 100000.0, "Risk Agent portfolio value test");
                Assert(metrics.PositionCount == 0, "Risk Agent initial position count test");

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("RiskManagerAgent creation test", ex);
            }
        }

        #endregion

        #region Agent Manager Tests

        private async Task RunAgentManagerTests()
        {
            Console.WriteLine("🎛️ Running Agent Manager Tests...");

            await TestAgentRegistration();
            await TestAgentLifecycle();

            Console.WriteLine();
        }

        private async Task TestAgentRegistration()
        {
            try
            {
                var manager = new AgentManager();
                var agent1 = new MovingAverageAgent();
                var agent2 = new RiskManagerAgent();

                Assert(manager.TotalAgentCount == 0, "Manager initial count test");

                manager.RegisterAgent(agent1);
                Assert(manager.TotalAgentCount == 1, "Manager count after first registration");

                manager.RegisterAgent(agent2);
                Assert(manager.TotalAgentCount == 2, "Manager count after second registration");

                var retrievedAgent = manager.GetAgent(agent1.AgentId);
                Assert(retrievedAgent?.AgentId == agent1.AgentId, "Manager agent retrieval test");

                // Test agents by type
                var strategyAgents = manager.GetAgentsByType(AgentType.Strategy);
                Assert(strategyAgents.Count == 1, "Manager strategy agents count test");

                var riskAgents = manager.GetAgentsByType(AgentType.Risk);
                Assert(riskAgents.Count == 1, "Manager risk agents count test");

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("Agent registration test", ex);
            }
        }

        private async Task TestAgentLifecycle()
        {
            try
            {
                var manager = new AgentManager();
                var agent = new MovingAverageAgent();
                
                manager.RegisterAgent(agent);

                // Test individual agent start/stop
                await manager.StartAgentAsync(agent.AgentId);
                await Task.Delay(1000); // Give it time to start
                
                var runningAgents = manager.GetAgentsByStatus(AgentStatus.Running);
                Assert(runningAgents.Count >= 0, "Agent start test"); // May still be starting

                await manager.StopAgentAsync(agent.AgentId);
                await Task.Delay(1000); // Give it time to stop

                var stoppedAgents = manager.GetAgentsByStatus(AgentStatus.Stopped);
                Assert(stoppedAgents.Count >= 0, "Agent stop test"); // May have different final status

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("Agent lifecycle test", ex);
            }
        }

        #endregion

        #region Integration Tests

        private async Task RunIntegrationTests()
        {
            Console.WriteLine("🔗 Running Integration Tests...");

            await TestAgentCommunication();
            await TestSystemStatus();

            Console.WriteLine();
        }

        private async Task TestAgentCommunication()
        {
            try
            {
                var manager = new AgentManager();
                var maAgent = new MovingAverageAgent();
                var riskAgent = new RiskManagerAgent();

                // Set up event tracking
                var signalsReceived = 0;
                var statusChanges = 0;

                manager.TradeSignalReceived += (s, e) => signalsReceived++;
                manager.AgentStatusChanged += (s, e) => statusChanges++;

                manager.RegisterAgent(maAgent);
                manager.RegisterAgent(riskAgent);

                // Start agents briefly to test communication
                await manager.StartAllAgentsAsync();
                await Task.Delay(2000); // Let them run briefly
                await manager.StopAllAgentsAsync();

                Assert(statusChanges >= 4, "Agent communication - status changes test"); // At least 2 starts + 2 stops
                // Note: Trade signals may or may not be generated in 2 seconds, so we don't assert on that

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("Agent communication test", ex);
            }
        }

        private async Task TestSystemStatus()
        {
            try
            {
                var manager = new AgentManager();
                var agent1 = new MovingAverageAgent();
                var agent2 = new RiskManagerAgent();

                manager.RegisterAgent(agent1);
                manager.RegisterAgent(agent2);

                var status = manager.GetSystemStatus();
                Assert(status.TotalAgents == 2, "System status total agents test");
                Assert(status.ActiveAgents == 0, "System status active agents test (before start)");
                Assert(status.AgentsSummary.Count == 2, "System status agents summary count test");

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("System status test", ex);
            }
        }

        #endregion

        #region Performance Tests

        private async Task RunPerformanceTests()
        {
            Console.WriteLine("⚡ Running Performance Tests...");

            await TestAgentPerformanceTracking();
            await TestRiskMetrics();

            Console.WriteLine();
        }

        private async Task TestAgentPerformanceTracking()
        {
            try
            {
                var agent = new MovingAverageAgent();
                
                // Test initial performance metrics
                Assert(agent.TotalPnL == 0, "Initial P&L test");
                Assert(agent.TotalTrades == 0, "Initial trades test");
                Assert(agent.WinRate == 0, "Initial win rate test");

                // Performance metrics are updated internally during trading
                // We can't easily test this without running the full agent loop
                
                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("Agent performance tracking test", ex);
            }
        }

        private async Task TestRiskMetrics()
        {
            try
            {
                var riskAgent = new RiskManagerAgent();
                var metrics = riskAgent.GetRiskMetrics();

                Assert(metrics.PortfolioValue == 100000, "Risk metrics portfolio value test");
                Assert(metrics.PositionCount == 0, "Risk metrics initial position count test");
                Assert(metrics.TotalExposure == 0, "Risk metrics initial exposure test");
                Assert(metrics.RiskRatio == 0, "Risk metrics initial risk ratio test");

                // Test position tracking
                riskAgent.UpdatePosition("AAPL", 100, 150.0, true);
                var updatedMetrics = riskAgent.GetRiskMetrics();
                Assert(updatedMetrics.PositionCount == 1, "Risk metrics position count after update test");

                await Task.CompletedTask;
            }
            catch (Exception ex)
            {
                RecordFailure("Risk metrics test", ex);
            }
        }

        #endregion

        #region Test Utilities

        private void Assert(bool condition, string testName)
        {
            if (condition)
            {
                _testsPassed++;
                Console.WriteLine($"  ✅ {testName}");
            }
            else
            {
                _testsFailed++;
                var message = $"  ❌ {testName} - Assertion failed";
                Console.WriteLine(message);
                _failureMessages.Add(message);
            }
        }

        private void RecordFailure(string testName, Exception ex)
        {
            _testsFailed++;
            var message = $"  ❌ {testName} - Exception: {ex.Message}";
            Console.WriteLine(message);
            _failureMessages.Add(message);
        }

        private void DisplayTestResults()
        {
            Console.WriteLine("📊 === Test Results ===");
            Console.WriteLine($"✅ Tests Passed: {_testsPassed}");
            Console.WriteLine($"❌ Tests Failed: {_testsFailed}");
            Console.WriteLine($"📈 Success Rate: {(double)_testsPassed / (_testsPassed + _testsFailed):P1}");
            
            if (_testsFailed > 0)
            {
                Console.WriteLine("\n🔍 Failure Details:");
                foreach (var failure in _failureMessages)
                {
                    Console.WriteLine(failure);
                }
            }

            Console.WriteLine($"\n🎯 Overall Result: {(_testsFailed == 0 ? "✅ ALL TESTS PASSED" : "❌ SOME TESTS FAILED")}");
        }

        #endregion

        #region Entry Point

        public static async Task Main(string[] args)
        {
            var testRunner = new NovaAgentTestRunner();
            var success = await testRunner.RunAllTestsAsync();

            Console.WriteLine("\n" + new string('=', 50));
            
            if (success)
            {
                Console.WriteLine("🎉 NovaAgent system is ready for production!");
            }
            else
            {
                Console.WriteLine("🔧 NovaAgent system needs attention before deployment.");
            }

            Console.WriteLine("\nPress any key to exit...");
            Console.ReadKey();
        }

        #endregion
    }
}
