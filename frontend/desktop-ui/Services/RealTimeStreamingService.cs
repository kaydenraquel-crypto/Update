using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Net.WebSockets;
using System.Text;
using System.Text.Json;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Threading;
using Microsoft.Extensions.Logging;
using System.ComponentModel;
using System.Windows;

namespace NovaSignalDesktop.Services
{
    /// <summary>
    /// High-performance WebSocket client for real-time market data streaming
    /// </summary>
    public class RealTimeStreamingService : INotifyPropertyChanged, IDisposable
    {
        private readonly ILogger<RealTimeStreamingService> _logger;
        private ClientWebSocket _webSocket;
        private CancellationTokenSource _cancellationTokenSource;
        private readonly string _serverUrl;
        private readonly ConcurrentDictionary<string, SymbolSubscription> _subscriptions;
        private readonly Timer _heartbeatTimer;
        private readonly Timer _reconnectTimer;
        private bool _isConnected;
        private bool _isReconnecting;
        private int _reconnectAttempts;
        private const int MaxReconnectAttempts = 10;
        private const int HeartbeatInterval = 30000; // 30 seconds
        private const int ReconnectDelay = 5000; // 5 seconds

        // Performance tracking
        private long _messagesReceived;
        private long _bytesReceived;
        private DateTime _connectionStartTime;
        private readonly List<double> _latencySamples = new List<double>();

        public event PropertyChangedEventHandler PropertyChanged;
        public event EventHandler<MarketTickEventArgs> TickDataReceived;
        public event EventHandler<HistoricalDataEventArgs> HistoricalDataReceived;
        public event EventHandler<IndicatorsEventArgs> IndicatorsReceived;
        public event EventHandler<ConnectionStatusEventArgs> ConnectionStatusChanged;
        public event EventHandler<AlertEventArgs> AlertReceived;

        public bool IsConnected
        {
            get => _isConnected;
            private set
            {
                if (_isConnected != value)
                {
                    _isConnected = value;
                    OnPropertyChanged(nameof(IsConnected));
                    ConnectionStatusChanged?.Invoke(this, new ConnectionStatusEventArgs
                    {
                        IsConnected = value,
                        Timestamp = DateTime.Now
                    });
                }
            }
        }

        public bool IsReconnecting
        {
            get => _isReconnecting;
            private set
            {
                if (_isReconnecting != value)
                {
                    _isReconnecting = value;
                    OnPropertyChanged(nameof(IsReconnecting));
                }
            }
        }

        public int ActiveSubscriptions => _subscriptions.Count;

        public RealTimeStreamingService(string serverUrl = "ws://localhost:8004/ws/stream",
                                      ILogger<RealTimeStreamingService> logger = null)
        {
            _serverUrl = serverUrl;
            _logger = logger ?? Microsoft.Extensions.Logging.Abstractions.NullLogger<RealTimeStreamingService>.Instance;
            _subscriptions = new ConcurrentDictionary<string, SymbolSubscription>();

            // Initialize timers
            _heartbeatTimer = new Timer(SendHeartbeat, null, Timeout.Infinite, HeartbeatInterval);
            _reconnectTimer = new Timer(AttemptReconnect, null, Timeout.Infinite, Timeout.Infinite);
        }

        public async Task<bool> ConnectAsync()
        {
            try
            {
                if (_webSocket?.State == WebSocketState.Open)
                {
                    return true;
                }

                _logger.LogInformation("Connecting to real-time streaming server: {ServerUrl}", _serverUrl);

                _cancellationTokenSource?.Cancel();
                _cancellationTokenSource = new CancellationTokenSource();

                _webSocket?.Dispose();
                _webSocket = new ClientWebSocket();

                // Configure WebSocket options
                _webSocket.Options.KeepAliveInterval = TimeSpan.FromSeconds(30);

                await _webSocket.ConnectAsync(new Uri(_serverUrl), _cancellationTokenSource.Token);

                IsConnected = true;
                _reconnectAttempts = 0;
                _connectionStartTime = DateTime.Now;

                // Start heartbeat
                _heartbeatTimer.Change(HeartbeatInterval, HeartbeatInterval);

                // Start message listening
                _ = Task.Run(ListenForMessages, _cancellationTokenSource.Token);

                _logger.LogInformation("Connected to real-time streaming server");
                return true;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Failed to connect to streaming server");
                IsConnected = false;
                ScheduleReconnect();
                return false;
            }
        }

        public async Task DisconnectAsync()
        {
            try
            {
                IsConnected = false;
                _heartbeatTimer.Change(Timeout.Infinite, Timeout.Infinite);
                _reconnectTimer.Change(Timeout.Infinite, Timeout.Infinite);

                _cancellationTokenSource?.Cancel();

                if (_webSocket?.State == WebSocketState.Open)
                {
                    await _webSocket.CloseAsync(WebSocketCloseStatus.NormalClosure,
                                             "Client disconnecting", CancellationToken.None);
                }

                _logger.LogInformation("Disconnected from streaming server");
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error during disconnect");
            }
        }

        public async Task<bool> SubscribeToSymbolAsync(string symbol)
        {
            if (!IsConnected)
            {
                _logger.LogWarning("Cannot subscribe to {Symbol} - not connected", symbol);
                return false;
            }

            try
            {
                var subscription = new SymbolSubscription
                {
                    Symbol = symbol,
                    SubscribedAt = DateTime.Now,
                    IsActive = true
                };

                _subscriptions.TryAdd(symbol, subscription);

                var message = new
                {
                    action = "subscribe",
                    symbol = symbol
                };

                await SendMessageAsync(message);
                _logger.LogInformation("Subscribed to symbol: {Symbol}", symbol);
                return true;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Failed to subscribe to symbol: {Symbol}", symbol);
                return false;
            }
        }

        public async Task<bool> UnsubscribeFromSymbolAsync(string symbol)
        {
            try
            {
                _subscriptions.TryRemove(symbol, out _);

                if (IsConnected)
                {
                    var message = new
                    {
                        action = "unsubscribe",
                        symbol = symbol
                    };

                    await SendMessageAsync(message);
                }

                _logger.LogInformation("Unsubscribed from symbol: {Symbol}", symbol);
                return true;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Failed to unsubscribe from symbol: {Symbol}", symbol);
                return false;
            }
        }

        public async Task<bool> RequestHistoricalDataAsync(string symbol, string timeframe = "15m", int limit = 100)
        {
            if (!IsConnected)
            {
                return false;
            }

            try
            {
                var message = new
                {
                    action = "get_historical",
                    symbol = symbol,
                    timeframe = timeframe,
                    limit = limit
                };

                await SendMessageAsync(message);
                return true;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Failed to request historical data for {Symbol}", symbol);
                return false;
            }
        }

        private async Task SendMessageAsync(object message)
        {
            if (_webSocket?.State != WebSocketState.Open)
            {
                throw new InvalidOperationException("WebSocket is not connected");
            }

            var json = JsonSerializer.Serialize(message);
            var buffer = Encoding.UTF8.GetBytes(json);

            await _webSocket.SendAsync(new ArraySegment<byte>(buffer),
                                     WebSocketMessageType.Text,
                                     true,
                                     _cancellationTokenSource.Token);
        }

        private async Task ListenForMessages()
        {
            var buffer = new byte[8192];

            try
            {
                while (_webSocket.State == WebSocketState.Open && !_cancellationTokenSource.Token.IsCancellationRequested)
                {
                    var messageBuilder = new StringBuilder();
                    WebSocketReceiveResult result;

                    do
                    {
                        result = await _webSocket.ReceiveAsync(new ArraySegment<byte>(buffer),
                                                             _cancellationTokenSource.Token);

                        if (result.MessageType == WebSocketMessageType.Text)
                        {
                            messageBuilder.Append(Encoding.UTF8.GetString(buffer, 0, result.Count));
                        }
                        else if (result.MessageType == WebSocketMessageType.Close)
                        {
                            _logger.LogInformation("WebSocket closed by server");
                            IsConnected = false;
                            ScheduleReconnect();
                            return;
                        }

                    } while (!result.EndOfMessage);

                    if (messageBuilder.Length > 0)
                    {
                        var message = messageBuilder.ToString();
                        _messagesReceived++;
                        _bytesReceived += message.Length;

                        await ProcessMessage(message);
                    }
                }
            }
            catch (OperationCanceledException)
            {
                _logger.LogInformation("Message listening cancelled");
            }
            catch (WebSocketException ex)
            {
                _logger.LogError(ex, "WebSocket error during message listening");
                IsConnected = false;
                ScheduleReconnect();
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Unexpected error during message listening");
                IsConnected = false;
                ScheduleReconnect();
            }
        }

        private async Task ProcessMessage(string messageJson)
        {
            try
            {
                using var document = JsonDocument.Parse(messageJson);
                var root = document.RootElement;

                if (!root.TryGetProperty("type", out var typeElement))
                {
                    return;
                }

                var messageType = typeElement.GetString();

                switch (messageType)
                {
                    case "tick":
                    case "cached_tick":
                        await ProcessTickMessage(root);
                        break;

                    case "historical":
                        await ProcessHistoricalMessage(root);
                        break;

                    case "pong":
                        ProcessPongMessage(root);
                        break;

                    case "alert":
                        await ProcessAlertMessage(root);
                        break;

                    default:
                        _logger.LogDebug("Unknown message type: {MessageType}", messageType);
                        break;
                }
            }
            catch (JsonException ex)
            {
                _logger.LogError(ex, "Failed to parse message JSON: {Message}", messageJson);
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing message");
            }
        }

        private async Task ProcessTickMessage(JsonElement root)
        {
            try
            {
                if (!root.TryGetProperty("symbol", out var symbolElement) ||
                    !root.TryGetProperty("data", out var dataElement))
                {
                    return;
                }

                var symbol = symbolElement.GetString();
                var data = dataElement;

                var tickData = new MarketTickData
                {
                    Symbol = symbol,
                    Timestamp = DateTime.Parse(data.GetProperty("timestamp").GetString()),
                    Price = data.GetProperty("price").GetDouble(),
                    Volume = data.GetProperty("volume").GetDouble(),
                    Source = data.GetProperty("source").GetString()
                };

                if (data.TryGetProperty("bid", out var bidElement) && bidElement.ValueKind != JsonValueKind.Null)
                {
                    tickData.Bid = bidElement.GetDouble();
                }

                if (data.TryGetProperty("ask", out var askElement) && askElement.ValueKind != JsonValueKind.Null)
                {
                    tickData.Ask = askElement.GetDouble();
                }

                // Process indicators if present
                TechnicalIndicatorsData indicators = null;
                if (root.TryGetProperty("indicators", out var indicatorsElement))
                {
                    indicators = ParseIndicators(indicatorsElement, symbol);
                }

                // Dispatch to UI thread
                await Application.Current.Dispatcher.InvokeAsync(() =>
                {
                    TickDataReceived?.Invoke(this, new MarketTickEventArgs
                    {
                        TickData = tickData,
                        Indicators = indicators
                    });

                    if (indicators != null)
                    {
                        IndicatorsReceived?.Invoke(this, new IndicatorsEventArgs
                        {
                            Indicators = indicators
                        });
                    }
                });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing tick message");
            }
        }

        private async Task ProcessHistoricalMessage(JsonElement root)
        {
            try
            {
                if (!root.TryGetProperty("symbol", out var symbolElement) ||
                    !root.TryGetProperty("data", out var dataArray))
                {
                    return;
                }

                var symbol = symbolElement.GetString();
                var timeframe = root.GetProperty("timeframe").GetString();
                var candles = new List<OHLCVData>();

                foreach (var candleElement in dataArray.EnumerateArray())
                {
                    var candle = new OHLCVData
                    {
                        Symbol = symbol,
                        Timestamp = DateTime.Parse(candleElement.GetProperty("timestamp").GetString()),
                        Open = candleElement.GetProperty("open").GetDouble(),
                        High = candleElement.GetProperty("high").GetDouble(),
                        Low = candleElement.GetProperty("low").GetDouble(),
                        Close = candleElement.GetProperty("close").GetDouble(),
                        Volume = candleElement.GetProperty("volume").GetDouble(),
                        Timeframe = timeframe
                    };

                    candles.Add(candle);
                }

                await Application.Current.Dispatcher.InvokeAsync(() =>
                {
                    HistoricalDataReceived?.Invoke(this, new HistoricalDataEventArgs
                    {
                        Symbol = symbol,
                        Timeframe = timeframe,
                        Candles = candles
                    });
                });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing historical message");
            }
        }

        private void ProcessPongMessage(JsonElement root)
        {
            try
            {
                if (root.TryGetProperty("timestamp", out var timestampElement))
                {
                    var serverTimestamp = timestampElement.GetDouble();
                    var currentTimestamp = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds() / 1000.0;
                    var latency = (currentTimestamp - serverTimestamp) * 1000; // Convert to ms

                    lock (_latencySamples)
                    {
                        _latencySamples.Add(latency);
                        if (_latencySamples.Count > 100)
                        {
                            _latencySamples.RemoveAt(0);
                        }
                    }
                }
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing pong message");
            }
        }

        private async Task ProcessAlertMessage(JsonElement root)
        {
            try
            {
                var alert = new AlertData
                {
                    Symbol = root.GetProperty("symbol").GetString(),
                    Timestamp = DateTime.Parse(root.GetProperty("timestamp").GetString()),
                    AlertType = root.GetProperty("alert_type").GetString(),
                    Severity = root.GetProperty("severity").GetString(),
                    Message = root.GetProperty("message").GetString()
                };

                if (root.TryGetProperty("data", out var dataElement))
                {
                    alert.Data = JsonSerializer.Deserialize<Dictionary<string, object>>(dataElement.GetRawText());
                }

                await Application.Current.Dispatcher.InvokeAsync(() =>
                {
                    AlertReceived?.Invoke(this, new AlertEventArgs
                    {
                        Alert = alert
                    });
                });
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error processing alert message");
            }
        }

        private TechnicalIndicatorsData ParseIndicators(JsonElement indicatorsElement, string symbol)
        {
            try
            {
                var indicators = new TechnicalIndicatorsData
                {
                    Symbol = symbol,
                    Timestamp = DateTime.Parse(indicatorsElement.GetProperty("timestamp").GetString())
                };

                if (indicatorsElement.TryGetProperty("rsi", out var rsiElement) &&
                    rsiElement.ValueKind != JsonValueKind.Null)
                {
                    indicators.RSI = rsiElement.GetDouble();
                }

                if (indicatorsElement.TryGetProperty("macd", out var macdElement) &&
                    macdElement.ValueKind != JsonValueKind.Null)
                {
                    indicators.MACD = macdElement.GetDouble();
                }

                if (indicatorsElement.TryGetProperty("macd_signal", out var macdSignalElement) &&
                    macdSignalElement.ValueKind != JsonValueKind.Null)
                {
                    indicators.MACDSignal = macdSignalElement.GetDouble();
                }

                if (indicatorsElement.TryGetProperty("bb_upper", out var bbUpperElement) &&
                    bbUpperElement.ValueKind != JsonValueKind.Null)
                {
                    indicators.BollingerUpper = bbUpperElement.GetDouble();
                }

                if (indicatorsElement.TryGetProperty("bb_middle", out var bbMiddleElement) &&
                    bbMiddleElement.ValueKind != JsonValueKind.Null)
                {
                    indicators.BollingerMiddle = bbMiddleElement.GetDouble();
                }

                if (indicatorsElement.TryGetProperty("bb_lower", out var bbLowerElement) &&
                    bbLowerElement.ValueKind != JsonValueKind.Null)
                {
                    indicators.BollingerLower = bbLowerElement.GetDouble();
                }

                if (indicatorsElement.TryGetProperty("sma_20", out var sma20Element) &&
                    sma20Element.ValueKind != JsonValueKind.Null)
                {
                    indicators.SMA20 = sma20Element.GetDouble();
                }

                if (indicatorsElement.TryGetProperty("ema_20", out var ema20Element) &&
                    ema20Element.ValueKind != JsonValueKind.Null)
                {
                    indicators.EMA20 = ema20Element.GetDouble();
                }

                return indicators;
            }
            catch (Exception ex)
            {
                _logger.LogError(ex, "Error parsing indicators");
                return null;
            }
        }

        private void SendHeartbeat(object state)
        {
            if (IsConnected)
            {
                _ = Task.Run(async () =>
                {
                    try
                    {
                        var message = new
                        {
                            action = "ping",
                            timestamp = DateTimeOffset.UtcNow.ToUnixTimeMilliseconds() / 1000.0
                        };

                        await SendMessageAsync(message);
                    }
                    catch (Exception ex)
                    {
                        _logger.LogError(ex, "Failed to send heartbeat");
                    }
                });
            }
        }

        private void ScheduleReconnect()
        {
            if (_reconnectAttempts < MaxReconnectAttempts && !IsReconnecting)
            {
                IsReconnecting = true;
                var delay = Math.Min(ReconnectDelay * (int)Math.Pow(2, _reconnectAttempts), 60000); // Max 1 minute
                _reconnectTimer.Change(delay, Timeout.Infinite);
                _logger.LogInformation("Scheduling reconnect attempt {Attempt} in {Delay}ms",
                                     _reconnectAttempts + 1, delay);
            }
        }

        private void AttemptReconnect(object state)
        {
            _ = Task.Run(async () =>
            {
                try
                {
                    _reconnectAttempts++;
                    _logger.LogInformation("Attempting reconnect {Attempt}/{MaxAttempts}",
                                         _reconnectAttempts, MaxReconnectAttempts);

                    var connected = await ConnectAsync();
                    if (connected)
                    {
                        IsReconnecting = false;

                        // Resubscribe to all symbols
                        foreach (var subscription in _subscriptions.Values)
                        {
                            if (subscription.IsActive)
                            {
                                await SubscribeToSymbolAsync(subscription.Symbol);
                            }
                        }
                    }
                    else
                    {
                        ScheduleReconnect();
                    }
                }
                catch (Exception ex)
                {
                    _logger.LogError(ex, "Reconnect attempt failed");
                    ScheduleReconnect();
                }
                finally
                {
                    if (_reconnectAttempts >= MaxReconnectAttempts)
                    {
                        IsReconnecting = false;
                        _logger.LogError("Max reconnect attempts reached. Manual reconnection required.");
                    }
                }
            });
        }

        public ConnectionStats GetConnectionStats()
        {
            var uptime = IsConnected ? DateTime.Now - _connectionStartTime : TimeSpan.Zero;
            double averageLatency = 0;

            lock (_latencySamples)
            {
                if (_latencySamples.Count > 0)
                {
                    averageLatency = _latencySamples.Sum() / _latencySamples.Count;
                }
            }

            return new ConnectionStats
            {
                IsConnected = IsConnected,
                Uptime = uptime,
                MessagesReceived = _messagesReceived,
                BytesReceived = _bytesReceived,
                AverageLatencyMs = averageLatency,
                ActiveSubscriptions = ActiveSubscriptions,
                ReconnectAttempts = _reconnectAttempts
            };
        }

        protected virtual void OnPropertyChanged(string propertyName)
        {
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
        }

        public void Dispose()
        {
            _heartbeatTimer?.Dispose();
            _reconnectTimer?.Dispose();
            _cancellationTokenSource?.Cancel();
            _webSocket?.Dispose();
            _cancellationTokenSource?.Dispose();
        }
    }

    // Data classes
    public class SymbolSubscription
    {
        public string Symbol { get; set; }
        public DateTime SubscribedAt { get; set; }
        public bool IsActive { get; set; }
    }

    public class MarketTickData
    {
        public string Symbol { get; set; }
        public DateTime Timestamp { get; set; }
        public double Price { get; set; }
        public double Volume { get; set; }
        public double? Bid { get; set; }
        public double? Ask { get; set; }
        public string Source { get; set; }
    }

    public class OHLCVData
    {
        public string Symbol { get; set; }
        public DateTime Timestamp { get; set; }
        public double Open { get; set; }
        public double High { get; set; }
        public double Low { get; set; }
        public double Close { get; set; }
        public double Volume { get; set; }
        public string Timeframe { get; set; }
    }

    public class TechnicalIndicatorsData
    {
        public string Symbol { get; set; }
        public DateTime Timestamp { get; set; }
        public double? RSI { get; set; }
        public double? MACD { get; set; }
        public double? MACDSignal { get; set; }
        public double? BollingerUpper { get; set; }
        public double? BollingerMiddle { get; set; }
        public double? BollingerLower { get; set; }
        public double? SMA20 { get; set; }
        public double? EMA20 { get; set; }
    }

    public class AlertData
    {
        public string Symbol { get; set; }
        public DateTime Timestamp { get; set; }
        public string AlertType { get; set; }
        public string Severity { get; set; }
        public string Message { get; set; }
        public Dictionary<string, object> Data { get; set; }
    }

    public class ConnectionStats
    {
        public bool IsConnected { get; set; }
        public TimeSpan Uptime { get; set; }
        public long MessagesReceived { get; set; }
        public long BytesReceived { get; set; }
        public double AverageLatencyMs { get; set; }
        public int ActiveSubscriptions { get; set; }
        public int ReconnectAttempts { get; set; }
    }

    // Event argument classes
    public class MarketTickEventArgs : EventArgs
    {
        public MarketTickData TickData { get; set; }
        public TechnicalIndicatorsData Indicators { get; set; }
    }

    public class HistoricalDataEventArgs : EventArgs
    {
        public string Symbol { get; set; }
        public string Timeframe { get; set; }
        public List<OHLCVData> Candles { get; set; }
    }

    public class IndicatorsEventArgs : EventArgs
    {
        public TechnicalIndicatorsData Indicators { get; set; }
    }

    public class ConnectionStatusEventArgs : EventArgs
    {
        public bool IsConnected { get; set; }
        public DateTime Timestamp { get; set; }
    }

    public class AlertEventArgs : EventArgs
    {
        public AlertData Alert { get; set; }
    }
}