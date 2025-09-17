using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using Skender.Stock.Indicators;

namespace NovaSignalDesktop.Services.Agents;

public class BacktesterAgent : IAgent
{
    public BacktesterConfig Config { get; private set; } = new BacktesterConfig();
    public void SetConfig(BacktesterConfig cfg) => Config = cfg;
    public string Id => "backtester";
    public string Name => "Backtester Agent";
    public string Description => "Runs quick backtests and saves metrics/artifacts.";
    public AgentState State { get; private set; } = AgentState.Stopped;
    public string[] RequestedTokens => new[] { "artifacts-write", "signals-write" };

    public event Action<string>? Log;

    private CancellationTokenSource? _cts;
    private readonly string _artifactsDir;

    public BacktesterAgent()
    {
        _artifactsDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "NovaSignal", "Agents", "artifacts", Id);
        Directory.CreateDirectory(_artifactsDir);
    }

    public async Task<bool> StartAsync(CancellationToken ct = default)
    {
        if (State == AgentState.Running || State == AgentState.Starting) return true;
        _cts = CancellationTokenSource.CreateLinkedTokenSource(ct);
        State = AgentState.Starting;
        Log?.Invoke("Backtester starting...");
        _ = Task.Run(RunOnceAsync, _cts.Token);
        State = AgentState.Running;
        return true;
    }

    public Task StopAsync(CancellationToken ct = default)
    {
        try { _cts?.Cancel(); } catch { }
        State = AgentState.Stopped;
        Log?.Invoke("Backtester stopped.");
        return Task.CompletedTask;
    }

    private async Task RunOnceAsync()
    {
        try
        {
            // Demo: generate synthetic price series and simple SMA cross signals
            var now = DateTime.UtcNow;
            var runId = now.ToString("yyyyMMdd_HHmmss");
            var runDir = Path.Combine(_artifactsDir, runId);
            Directory.CreateDirectory(runDir);

            List<Quote> quotes;
            try
            {
                if (!string.IsNullOrWhiteSpace(Config.CsvPath) && File.Exists(Config.CsvPath))
                {
                    Log?.Invoke($"Loading CSV: {Config.CsvPath}");
                    quotes = LoadQuotesFromCsv(Config.CsvPath!).ToList();
                }
                else
                {
                    // Synthetic series if no CSV specified
                    int n = 500;
                    double[] synth = new double[n];
                    var rnd = new Random(42);
                    synth[0] = 100;
                    for (int i = 1; i < n; i++)
                        synth[i] = synth[i - 1] * (1 + (rnd.NextDouble() - 0.5) * 0.01);

                    quotes = synth.Select((p, i) => new Quote
                    {
                        Date = now.Date.AddMinutes(i),
                        Open = (decimal)p,
                        High = (decimal)(p * 1.01),
                        Low = (decimal)(p * 0.99),
                        Close = (decimal)p,
                        Volume = 1
                    }).ToList();
                }
                // Date filter
                if (Config.From.HasValue)
                    quotes = quotes.Where(q => q.Date >= Config.From.Value).ToList();
                if (Config.To.HasValue)
                    quotes = quotes.Where(q => q.Date <= Config.To.Value).ToList();
            }
            catch (Exception ex)
            {
                Log?.Invoke("CSV load error: " + ex.Message + ". Falling back to synthetic data.");
                quotes = new List<Quote>();
                int n = 500;
                double[] synth = new double[n];
                var rnd = new Random(42);
                synth[0] = 100;
                for (int i = 1; i < n; i++)
                    synth[i] = synth[i - 1] * (1 + (rnd.NextDouble() - 0.5) * 0.01);
                quotes = synth.Select((p, i) => new Quote
                {
                    Date = now.Date.AddMinutes(i),
                    Open = (decimal)p,
                    High = (decimal)(p * 1.01),
                    Low = (decimal)(p * 0.99),
                    Close = (decimal)p,
                    Volume = 1
                }).ToList();
            }

            int fastLen = Config.FastLength <= 1 ? 10 : Config.FastLength;
            int slowLen = Config.SlowLength <= fastLen ? fastLen + 1 : Config.SlowLength;
            var smaFast = quotes.GetSma(fastLen).ToList();
            var smaSlow = quotes.GetSma(slowLen).ToList();

            // Simple SMA cross strategy (long-only): buy when fast > slow; flat otherwise
            bool longPos = false;
            double entry = 0.0;
            double pnl = 0.0;
            var trades = new List<(DateTime Time, string Side, double Price)>();

            for (int i = 0; i < quotes.Count; i++)
            {
                if (i < 30) continue;
                double fast = smaFast[i].Sma.HasValue ? (double)smaFast[i].Sma.Value : 0.0;
                double slow = smaSlow[i].Sma.HasValue ? (double)smaSlow[i].Sma.Value : 0.0;
                double close = (double)quotes[i].Close;
                if (!longPos && fast > slow)
                {
                    longPos = true; entry = close; trades.Add((quotes[i].Date, "BUY", close));
                }
                else if (longPos && fast <= slow)
                {
                    pnl += close - entry;
                    longPos = false; trades.Add((quotes[i].Date, "SELL", close));
                }
            }
            if (longPos)
            {
                double lastClose = (double)quotes[^1].Close;
                pnl += lastClose - entry;
                trades.Add((quotes[^1].Date, "SELL", lastClose));
            }

            // Metrics
            var metrics = new
            {
                RunId = runId,
                Symbol = Config.Symbol,
                Timeframe = Config.Timeframe,
                Trades = trades.Count,
                PnL = pnl,
                ReturnPct = pnl / (double)quotes[0].Close * 100.0,
                FastLength = fastLen,
                SlowLength = slowLen,
                From = Config.From,
                To = Config.To
            };
            var metricsPath = Path.Combine(runDir, "metrics.json");
            await File.WriteAllTextAsync(metricsPath, System.Text.Json.JsonSerializer.Serialize(metrics, new System.Text.Json.JsonSerializerOptions { WriteIndented = true }));

            // Chart image generation is not implemented; runtime charting handled by ChartNova (Lightweight Charts)
            Log?.Invoke("Chart image export skipped - use ChartNova in-app view");

            Log?.Invoke($"Backtest complete. Trades={metrics.Trades} PnL={metrics.PnL:0.00}. Artifacts: {runDir}");
        }
        catch (Exception ex)
        {
            State = AgentState.Error;
            Log?.Invoke("Backtester error: " + ex.Message);
        }
        finally
        {
            State = AgentState.Stopped;
        }
    }

    private IEnumerable<Quote> LoadQuotesFromCsv(string path)
    {
        // Expects headers: Date,Open,High,Low,Close,Volume (Date in ISO or parseable)
        foreach (var line in File.ReadLines(path).Skip(1))
        {
            var parts = line.Split(',', ';', '\t');
            if (parts.Length < 5) continue;
            if (!DateTime.TryParse(parts[0], out var dt)) continue;
            if (!decimal.TryParse(parts[1], out var open)) continue;
            if (!decimal.TryParse(parts[2], out var high)) continue;
            if (!decimal.TryParse(parts[3], out var low)) continue;
            if (!decimal.TryParse(parts[4], out var close)) continue;
            decimal vol = 0m; if (parts.Length > 5) decimal.TryParse(parts[5], out vol);
            yield return new Quote { Date = dt, Open = open, High = high, Low = low, Close = close, Volume = vol };
        }
    }
}
