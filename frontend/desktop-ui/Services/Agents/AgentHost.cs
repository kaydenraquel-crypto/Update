using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services.Agents;

public class AgentInfo
{
    public string Id { get; set; } = string.Empty;
    public string Name { get; set; } = string.Empty;
    public string Description { get; set; } = string.Empty;
    public string[] RequestedTokens { get; set; } = Array.Empty<string>();
    public string GrantedTokensText { get; set; } = string.Empty;
    public string LogTail { get; set; } = string.Empty;
    public IAgent? Instance { get; set; }
}

public class AgentHost
{
    private readonly Dictionary<string, AgentInfo> _agents = new();
    private readonly TokenRegister _tokens;
    private readonly string _logsDir;

    public AgentHost(TokenRegister tokens)
    {
        _tokens = tokens;
        _logsDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "NovaSignal", "Agents", "logs");
        Directory.CreateDirectory(_logsDir);
    }

    public IEnumerable<AgentInfo> All() => _agents.Values.ToList();

    public void Register(IAgent agent)
    {
        var info = new AgentInfo
        {
            Id = agent.Id,
            Name = agent.Name,
            Description = agent.Description,
            RequestedTokens = agent.RequestedTokens,
            Instance = agent
        };
        agent.Log += (line) => AppendLog(agent.Id, line);
        _agents[agent.Id] = info;
    }

    public async Task<bool> StartAsync(string agentId, CancellationToken ct = default)
    {
        if (!_agents.TryGetValue(agentId, out var info) || info.Instance == null) return false;
        // Acquire requested tokens with default TTL
        foreach (var tok in info.RequestedTokens)
            _tokens.TryAcquire(tok, agentId, TimeSpan.FromMinutes(5));
        info.GrantedTokensText = string.Join(", ", _tokens.Snapshot().Where(x => x.AgentId == agentId).Select(x => x.Resource));
        return await info.Instance.StartAsync(ct);
    }

    public async Task StopAsync(string agentId, CancellationToken ct = default)
    {
        if (!_agents.TryGetValue(agentId, out var info) || info.Instance == null) return;
        await info.Instance.StopAsync(ct);
        // Revoke tokens
        foreach (var tok in info.RequestedTokens)
            _tokens.Revoke(tok);
        info.GrantedTokensText = string.Empty;
    }

    private void AppendLog(string agentId, string text)
    {
        try
        {
            var path = Path.Combine(_logsDir, agentId + ".log");
            File.AppendAllText(path, text + Environment.NewLine);
            // keep a short tail in memory for UI binding (refresh pattern: caller pulls All())
            if (_agents.TryGetValue(agentId, out var info))
            {
                info.LogTail += text + "\n";
                if (info.LogTail.Length > 8000)
                    info.LogTail = info.LogTail[^8000..];
            }
        }
        catch { }
    }
}
