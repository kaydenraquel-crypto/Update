using System;
using System.Threading;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services.Agents;

public enum AgentState { Stopped, Starting, Running, Stopping, Error }

public interface IAgent
{
    string Id { get; }
    string Name { get; }
    string Description { get; }
    AgentState State { get; }
    string[] RequestedTokens { get; }

    event Action<string>? Log;
    Task<bool> StartAsync(CancellationToken ct = default);
    Task StopAsync(CancellationToken ct = default);
}
