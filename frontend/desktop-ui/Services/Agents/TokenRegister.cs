using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Text;

namespace NovaSignalDesktop.Services.Agents;

public class TokenLease
{
    public string Resource { get; set; } = string.Empty; // e.g., orders-write
    public string AgentId { get; set; } = string.Empty;
    public DateTime ExpiresUtc { get; set; }
    public int Priority { get; set; } = 0;
}

public class TokenRegister
{
    private readonly ConcurrentDictionary<string, TokenLease> _leases = new();
    private readonly string _eventsLog;

    public TokenRegister()
    {
        var dir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "NovaSignal", "Agents", "community");
        Directory.CreateDirectory(dir);
        _eventsLog = Path.Combine(dir, "events.jsonl");
    }

    public bool TryAcquire(string resource, string agentId, TimeSpan ttl, int priority = 0)
    {
        var now = DateTime.UtcNow;
        var lease = new TokenLease { Resource = resource, AgentId = agentId, ExpiresUtc = now.Add(ttl), Priority = priority };
        return _leases.AddOrUpdate(resource, lease, (r, existing) =>
        {
            if (existing.ExpiresUtc <= now) return lease;
            // If existing is active, only replace if higher priority
            if (priority > existing.Priority) return lease;
            return existing;
        }) == lease && LogEvent("acquire", lease);
    }

    public bool Renew(string resource, string agentId, TimeSpan ttl)
    {
        var now = DateTime.UtcNow;
        if (_leases.TryGetValue(resource, out var existing) && existing.AgentId == agentId)
        {
            existing.ExpiresUtc = now.Add(ttl);
            LogEvent("renew", existing);
            return true;
        }
        return false;
    }

    public void Revoke(string resource)
    {
        if (_leases.TryRemove(resource, out var lease))
        {
            LogEvent("revoke", lease);
        }
    }

    public IReadOnlyCollection<TokenLease> Snapshot()
    {
        var now = DateTime.UtcNow;
        var list = new List<TokenLease>();
        foreach (var kv in _leases)
        {
            if (kv.Value.ExpiresUtc <= now) continue;
            list.Add(kv.Value);
        }
        return list;
    }

    private bool LogEvent(string type, TokenLease lease)
    {
        try
        {
            var line = $"{{\"ts\":\"{DateTime.UtcNow:o}\",\"type\":\"{type}\",\"resource\":\"{lease.Resource}\",\"agent\":\"{lease.AgentId}\",\"expires\":\"{lease.ExpiresUtc:o}\",\"priority\":{lease.Priority}}}";
            File.AppendAllText(_eventsLog, line + Environment.NewLine, Encoding.UTF8);
            return true;
        }
        catch { return false; }
    }
}
