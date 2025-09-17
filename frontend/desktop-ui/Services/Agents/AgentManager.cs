using System;
using System.Collections.Generic;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using NovaSignalDesktop.Services;

namespace NovaSignalDesktop.Services.Agents;

public class AgentManager : IDisposable
{
    private readonly Dictionary<string, IAgent> _agents = new();
    private readonly RealTimeMarketDataService _marketDataService;
    private readonly CancellationTokenSource _cts = new();
    private bool _isRunning = false;
    
    public event Action<string, string>? AgentLog;
    public event Action<string, AgentState>? AgentStateChanged;
    
    public IReadOnlyDictionary<string, IAgent> Agents => _agents;
    
    public AgentManager(RealTimeMarketDataService marketDataService)
    {
        _marketDataService = marketDataService;
        InitializeAgents();
    }
    
    private void InitializeAgents()
    {
        var agents = new IAgent[]
        {
            new MarketScannerAgent(),
            new RiskMonitorAgent(),
            new PredictionAgent(_marketDataService),
            new NewsAnalyzerAgent(),
            new PortfolioManagerAgent()
        };
        
        foreach (var agent in agents)
        {
            _agents[agent.Id] = agent;
            agent.Log += message => AgentLog?.Invoke(agent.Id, message);
        }
    }
    
    public async Task StartAllAgentsAsync()
    {
        if (_isRunning) return;
        
        _isRunning = true;
        var tasks = new List<Task>();
        
        foreach (var agent in _agents.Values)
        {
            tasks.Add(agent.StartAsync(_cts.Token));
        }
        
        await Task.WhenAll(tasks);
        AgentLog?.Invoke("system", "🚀 All agents started successfully");
    }
    
    public async Task StopAllAgentsAsync()
    {
        if (!_isRunning) return;
        
        _isRunning = false;
        var tasks = new List<Task>();
        
        foreach (var agent in _agents.Values)
        {
            tasks.Add(agent.StopAsync(_cts.Token));
        }
        
        await Task.WhenAll(tasks);
        AgentLog?.Invoke("system", "🛑 All agents stopped");
    }
    
    public async Task<bool> StartAgentAsync(string agentId)
    {
        if (_agents.TryGetValue(agentId, out var agent))
        {
            return await agent.StartAsync(_cts.Token);
        }
        return false;
    }
    
    public async Task StopAgentAsync(string agentId)
    {
        if (_agents.TryGetValue(agentId, out var agent))
        {
            await agent.StopAsync(_cts.Token);
        }
    }
    
    public List<string> GetAgentLogs(string agentId, int maxLines = 50)
    {
        // In a real implementation, you'd store logs per agent
        return new List<string>();
    }
    
    public void Dispose()
    {
        _cts.Cancel();
        StopAllAgentsAsync().Wait(5000);
        _cts.Dispose();
    }
}