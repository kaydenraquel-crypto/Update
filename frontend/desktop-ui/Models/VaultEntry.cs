using System;
using System.Collections.Generic;

namespace NovaSignalDesktop.Models;

public class VaultEntry
{
    // Provider id (e.g., "anthropic")
    public string ProviderId { get; set; } = string.Empty;

    // Specific key name (e.g., "CLAUDE_API_KEY" or "BINANCE_API_SECRET")
    public string KeyName { get; set; } = string.Empty;

    // Optional profile name (default if empty)
    public string Profile { get; set; } = "default";

    // Base64 of ProtectedData.Protect(cipherText)
    public string Cipher { get; set; } = string.Empty;

    // Last updated time (UTC)
    public DateTime UpdatedUtc { get; set; } = DateTime.UtcNow;
}

public class VaultFileModel
{
    public int Version { get; set; } = 1;

    // Current selected profile
    public string CurrentProfile { get; set; } = "default";

    // Available profiles
    public List<string> Profiles { get; set; } = new() { "default" };

    public List<VaultEntry> Entries { get; set; } = new();
}
