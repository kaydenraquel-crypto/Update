using System.Collections.Generic;

namespace NovaSignalDesktop.Models;

public class ApiProvider
{
    public string Id { get; set; } = string.Empty;           // e.g., "anthropic"
    public string DisplayName { get; set; } = string.Empty;  // e.g., "Anthropic Claude"
    public string WebsiteUrl { get; set; } = string.Empty;   // sign-up / key page
    public string Pricing { get; set; } = "Unknown";        // Free, Paid, Freemium, Self-hosted

    // Category for filtering: LLM, Data, Broker
    public string Category { get; set; } = "Other";

    // UI icon (emoji or glyph)
    public string Icon { get; set; } = "🔑";

    // One or more key fields for this provider (e.g., API key, secret)
    public List<string> KeyFields { get; set; } = new List<string>();

    // Optional description
    public string? Description { get; set; }

    // Optional notes and rate limit tips
    public string? Notes { get; set; }
    public string? RateLimits { get; set; }

    // Optional quick tips for onboarding/configuration
    public string? Tips { get; set; }
}
