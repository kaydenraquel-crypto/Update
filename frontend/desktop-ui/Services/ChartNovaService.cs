using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.Wpf;
using Newtonsoft.Json;
using System;
using System.Collections.Generic;
using System.IO;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services
{
    public class ChartNovaService
    {
        private WebView2 _webView;
        private bool _isInitialized = false;
        private string _chartNovaPath;

        public event EventHandler<ChartNovaEventArgs>? ChartInitialized;
        public event EventHandler<ChartNovaEventArgs>? DataLoaded;
        public event EventHandler<ChartNovaEventArgs>? IndicatorAdded;
        public event EventHandler<ChartNovaEventArgs>? IndicatorRemoved;
        public event EventHandler<ChartNovaEventArgs>? ChartCleared;
        public event EventHandler<ChartNovaEventArgs>? HeikinAshiToggled;

        public ChartNovaService(WebView2 webView)
        {
            _webView = webView ?? throw new ArgumentNullException(nameof(webView));
            // Prefer the built webapp (dist) so desktop uses the exact same engine/UI as the web
            var baseDir = AppDomain.CurrentDomain.BaseDirectory;
            var webappDist = Path.Combine(baseDir, "webapp", "dist");
            var chartNovaLegacy = Path.Combine(baseDir, "ChartNova");
            _chartNovaPath = Directory.Exists(webappDist) ? webappDist : chartNovaLegacy;
            Console.WriteLine($"ChartNovaService: Initialized with path: {_chartNovaPath}");
        }

        public async Task InitializeAsync()
        {
            try
            {
                Console.WriteLine("ChartNovaService: Starting initialization...");
                
                // Ensure WebView2 environment is initialized
                await _webView.EnsureCoreWebView2Async();
                Console.WriteLine("ChartNovaService: WebView2 environment initialized");

                // Set up message handler
                _webView.CoreWebView2.WebMessageReceived += OnWebMessageReceived;
                Console.WriteLine("ChartNovaService: Message handler set up");

                // Set up virtual host mapping for local files
                _webView.CoreWebView2.SetVirtualHostNameToFolderMapping(
                    "chartnova.local",
                    _chartNovaPath,
                    CoreWebView2HostResourceAccessKind.Allow);
                Console.WriteLine($"ChartNovaService: Virtual host mapping set up for {_chartNovaPath}");

                // Navigate to an embedded chart route hosted from webapp dist (fallback to legacy chart.html)
                var chartHtmlPath = Directory.Exists(Path.Combine(_chartNovaPath, "assets"))
                    ? "https://chartnova.local/index.html?embed=chart"
                    : "https://chartnova.local/chart.html";
                Console.WriteLine($"ChartNovaService: Navigating to {chartHtmlPath}");
                _webView.CoreWebView2.Navigate(chartHtmlPath);

                // Set basic navigation event handlers
                _webView.CoreWebView2.NavigationCompleted += OnNavigationCompleted;
                Console.WriteLine("ChartNovaService: Navigation handlers set up");
            }
            catch (Exception ex)
            {
                Console.WriteLine($"ChartNovaService: Initialization failed: {ex.Message}");
                throw new InvalidOperationException($"Failed to initialize ChartNova: {ex.Message}", ex);
            }
        }

        private void OnNavigationCompleted(object? sender, CoreWebView2NavigationCompletedEventArgs e)
        {
            Console.WriteLine($"ChartNovaService: Navigation completed. Success: {e.IsSuccess}");
            if (!e.IsSuccess)
            {
                Console.WriteLine($"ChartNovaService: Navigation failed with WebErrorStatus: {e.WebErrorStatus}");
            }
            
            if (e.IsSuccess)
            {
                // Chart will initialize itself via JavaScript
            }
            else
            {
                // Handle navigation error
                var errorArgs = new ChartNovaEventArgs("NavigationError", false, $"Navigation failed: {e.WebErrorStatus}");
                ChartInitialized?.Invoke(this, errorArgs);
            }
        }

        private void OnWebMessageReceived(object? sender, CoreWebView2WebMessageReceivedEventArgs e)
        {
            try
            {
                var messageJson = e.TryGetWebMessageAsString();
                Console.WriteLine($"ChartNovaService: Received raw message: {messageJson}");
                
                if (string.IsNullOrWhiteSpace(messageJson))
                {
                    Console.WriteLine("ChartNovaService: Received empty or null message");
                    return;
                }
                
                var message = JsonConvert.DeserializeObject<ChartNovaMessage>(messageJson);
                Console.WriteLine($"ChartNovaService: Parsed message - Type: {message?.Type}, Event: {message?.Event}");

                if (message?.Type == "ChartNovaEvent" || message?.Event != null)
                {
                    var eventName = message.Event ?? "Unknown";
                    var success = message.Data?.Success ?? false;
                    var error = message.Data?.Error;
                    
                    Console.WriteLine($"ChartNovaService: Processing event '{eventName}' with success={success}");
                    var eventArgs = new ChartNovaEventArgs(eventName, success, error);
                    
                    switch (eventName)
                    {
                        case "TestMessage":
                            Console.WriteLine($"ChartNovaService: Test message received - Success: {success}, Data: {message.Data}");
                            break;
                        case "ChartInitialized":
                            _isInitialized = success;
                            Console.WriteLine($"ChartNovaService: Chart initialized = {_isInitialized}");
                            ChartInitialized?.Invoke(this, eventArgs);
                            break;
                        case "DataLoaded":
                            DataLoaded?.Invoke(this, eventArgs);
                            break;
                        case "IndicatorAdded":
                            IndicatorAdded?.Invoke(this, eventArgs);
                            break;
                        case "IndicatorRemoved":
                            IndicatorRemoved?.Invoke(this, eventArgs);
                            break;
                        case "ChartCleared":
                            ChartCleared?.Invoke(this, eventArgs);
                            break;
                        default:
                            Console.WriteLine($"ChartNovaService: Unknown event type: {eventName}");
                            break;
                    }
                }
                else
                {
                    Console.WriteLine($"ChartNovaService: Message not recognized as ChartNovaEvent");
                }
            }
            catch (Exception ex)
            {
                var rawMessage = "";
                try 
                {
                    rawMessage = e.TryGetWebMessageAsString();
                }
                catch (Exception msgEx)
                {
                    Console.WriteLine($"ChartNovaService: Error getting raw message: {msgEx.Message}");
                }
                
                Console.WriteLine($"ChartNovaService: Message parsing error: {ex.Message}");
                Console.WriteLine($"ChartNovaService: Exception type: {ex.GetType().Name}");
                Console.WriteLine($"ChartNovaService: Stack trace: {ex.StackTrace}");
                Console.WriteLine($"ChartNovaService: Raw message: '{rawMessage}'");
            }
        }

        public async Task LoadOHLCDataAsync(IEnumerable<OHLCData> ohlcData, string symbol, string timeframe)
        {
            if (!_isInitialized)
            {
                throw new InvalidOperationException("ChartNova is not initialized");
            }

            try
            {
                var dataJson = JsonConvert.SerializeObject(ohlcData);
                var script = $"window.ChartNova?.loadOHLCData({dataJson}, '{symbol}', '{timeframe}');";
                
                await _webView.CoreWebView2.ExecuteScriptAsync(script);
            }
            catch (Exception ex)
            {
                throw new InvalidOperationException($"Failed to load OHLC data: {ex.Message}", ex);
            }
        }

        public async Task UpdateDataAsync(OHLCData ohlcPoint)
        {
            if (!_isInitialized)
            {
                return; // Silently ignore if not initialized
            }

            try
            {
                var dataJson = JsonConvert.SerializeObject(ohlcPoint);
                var script = $"window.ChartNova?.updateData({dataJson});";
                
                await _webView.CoreWebView2.ExecuteScriptAsync(script);
            }
            catch (Exception ex)
            {
                System.Diagnostics.Debug.WriteLine($"Failed to update data: {ex.Message}");
            }
        }

        public async Task AddIndicatorAsync(string name, IndicatorType type, IEnumerable<IndicatorData> data, IndicatorOptions? options = null)
        {
            if (!_isInitialized)
            {
                throw new InvalidOperationException("ChartNova is not initialized");
            }

            try
            {
                var dataJson = JsonConvert.SerializeObject(data);
                var optionsJson = options != null ? JsonConvert.SerializeObject(options) : "{}";
                var typeString = type.ToString().ToLowerInvariant();
                
                var script = $"window.ChartNova?.addIndicator('{name}', '{typeString}', {dataJson}, {optionsJson});";
                
                await _webView.CoreWebView2.ExecuteScriptAsync(script);
            }
            catch (Exception ex)
            {
                throw new InvalidOperationException($"Failed to add indicator: {ex.Message}", ex);
            }
        }

        public async Task RemoveIndicatorAsync(string name)
        {
            if (!_isInitialized)
            {
                return;
            }

            try
            {
                var script = $"window.ChartNova?.removeIndicator('{name}');";
                await _webView.CoreWebView2.ExecuteScriptAsync(script);
            }
            catch (Exception ex)
            {
                System.Diagnostics.Debug.WriteLine($"Failed to remove indicator: {ex.Message}");
            }
        }

        public async Task ClearChartAsync()
        {
            if (!_isInitialized)
            {
                return;
            }

            try
            {
                var script = "window.ChartNova?.clearChart();";
                await _webView.CoreWebView2.ExecuteScriptAsync(script);
            }
            catch (Exception ex)
            {
                System.Diagnostics.Debug.WriteLine($"Failed to clear chart: {ex.Message}");
            }
        }

        public async Task ToggleHeikinAshiAsync()
        {
            if (!_isInitialized)
            {
                return;
            }

            try
            {
                var script = "window.ChartNova?.toggleHeikinAshi();";
                await _webView.CoreWebView2.ExecuteScriptAsync(script);
            }
            catch (Exception ex)
            {
                System.Diagnostics.Debug.WriteLine($"Failed to toggle Heikin Ashi: {ex.Message}");
            }
        }

        public bool IsInitialized => _isInitialized;

        public void Dispose()
        {
            if (_webView?.CoreWebView2 != null)
            {
                _webView.CoreWebView2.WebMessageReceived -= OnWebMessageReceived;
                _webView.CoreWebView2.NavigationCompleted -= OnNavigationCompleted;
            }
        }
    }

    // Data models
    public class OHLCData
    {
        public long Time { get; set; }
        public double Open { get; set; }
        public double High { get; set; }
        public double Low { get; set; }
        public double Close { get; set; }
        public double? Volume { get; set; }
    }

    public class IndicatorData
    {
        public long Time { get; set; }
        public double Value { get; set; }
    }

    public class IndicatorOptions
    {
        public string? Color { get; set; }
        public int? LineWidth { get; set; }
        public Dictionary<string, object>? AdditionalOptions { get; set; }
    }

    public enum IndicatorType
    {
        Line,
        Histogram
    }

    // Event args
    public class ChartNovaEventArgs : EventArgs
    {
        public string EventName { get; }
        public bool Success { get; }
        public string? ErrorMessage { get; }
        public object? Data { get; }

        public ChartNovaEventArgs(string eventName, bool success, string? errorMessage = null, object? data = null)
        {
            EventName = eventName;
            Success = success;
            ErrorMessage = errorMessage;
            Data = data;
        }
    }

    // Internal message models
    internal class ChartNovaMessage
    {
        public string? Type { get; set; }
        public string? Event { get; set; }
        public ChartNovaMessageData? Data { get; set; }
    }

    internal class ChartNovaMessageData
    {
        public bool Success { get; set; }
        public string? Error { get; set; }
        public string? Symbol { get; set; }
        public string? Timeframe { get; set; }
        public int? DataPoints { get; set; }
        public string? Name { get; set; }
        public string? Type { get; set; }
    }
}
