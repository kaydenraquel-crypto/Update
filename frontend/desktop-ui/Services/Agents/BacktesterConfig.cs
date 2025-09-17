using System;

namespace NovaSignalDesktop.Services.Agents;

public class BacktesterConfig
{
    public string Symbol { get; set; } = "AAPL";
    public string Timeframe { get; set; } = "15m";
    public DateTime? From { get; set; }
    public DateTime? To { get; set; }
    public int FastLength { get; set; } = 10;
    public int SlowLength { get; set; } = 30;
    public string? CsvPath { get; set; }
}
