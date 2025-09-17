using System;
using System.Collections.Generic;
using System.ComponentModel;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Threading;

namespace NovaSignalDesktop
{
    /// <summary>
    /// SuperNova AI Chat Control - Interactive AI Trading Advisor
    /// </summary>
    public partial class SuperNovaChat : UserControl, INotifyPropertyChanged
    {
        #region Properties

        private string _chatInputText = "";
        public string ChatInputText
        {
            get => _chatInputText;
            set
            {
                _chatInputText = value;
                OnPropertyChanged();
                OnPropertyChanged(nameof(CanSendMessage));
            }
        }

        public bool CanSendMessage => !string.IsNullOrWhiteSpace(ChatInputText) && !_isProcessing;

        private bool _isProcessing = false;
        private bool _isConnected = true;

        private readonly HttpClient _httpClient;
        private readonly string _superNovaApiUrl = "http://localhost:8000";

        #endregion

        #region Events

        public event EventHandler<SuperNovaRecommendationEventArgs>? RecommendationReceived;
        public event PropertyChangedEventHandler? PropertyChanged;

        #endregion

        #region Constructor

        public SuperNovaChat()
        {
            InitializeComponent();
            DataContext = this;
            
            _httpClient = new HttpClient();
            _httpClient.Timeout = TimeSpan.FromSeconds(30);

            // Initialize connection status
            UpdateConnectionStatus();
            
            // Set initial focus
            Loaded += (s, e) => ChatInput.Focus();
            Unloaded += SuperNovaChat_Unloaded;
        }

        #endregion

        #region Event Handlers

        private async void SendButton_Click(object sender, RoutedEventArgs e)
        {
            await SendMessageAsync();
        }

        private async void ChatInput_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.Key == Key.Enter && !e.Key.HasFlag(Key.LeftShift) && !e.Key.HasFlag(Key.RightShift))
            {
                e.Handled = true;
                await SendMessageAsync();
            }
        }

        private async void QuickAction_Click(object sender, RoutedEventArgs e)
        {
            if (sender is Button button && button.Tag is string query)
            {
                ChatInputText = query;
                await SendMessageAsync();
            }
        }

        private void OptionsButton_Click(object sender, RoutedEventArgs e)
        {
            // Show options menu
            ShowOptionsMenu();
        }

        #endregion

        #region Core Functionality

        private async Task SendMessageAsync()
        {
            if (!CanSendMessage) return;

            var message = ChatInputText.Trim();
            ChatInputText = "";

            // Add user message to chat
            AddUserMessage(message);

            // Show processing state
            SetProcessingState(true);

            try
            {
                // Send to SuperNova API
                var response = await QuerySuperNovaAsync(message);

                if (response.Success && response.Recommendation != null)
                {
                    // Add SuperNova response
                    AddSuperNovaMessage(response.Recommendation);

                    // Fire recommendation event for chart integration
                    RecommendationReceived?.Invoke(this, new SuperNovaRecommendationEventArgs(response.Recommendation));
                }
                else
                {
                    // Show error message
                    AddSuperNovaMessage(new SuperNovaRecommendation
                    {
                        Action = "ERROR",
                        Rationale = response.Error ?? "Sorry, I encountered an error processing your request. Please try again.",
                        Symbol = "",
                        Confidence = 0
                    });
                }
            }
            catch (Exception ex)
            {
                // Handle connection errors
                AddSuperNovaMessage(new SuperNovaRecommendation
                {
                    Action = "ERROR",
                    Rationale = $"Connection error: {ex.Message}. Make sure SuperNova API is running on port 8002.",
                    Symbol = "",
                    Confidence = 0
                });
            }
            finally
            {
                SetProcessingState(false);
            }
        }

        private async Task<SuperNovaApiResponse> QuerySuperNovaAsync(string query)
        {
            var request = new
            {
                query = query,
                portfolio_value = 10000
            };

            var json = JsonSerializer.Serialize(request);
            var content = new StringContent(json, Encoding.UTF8, "application/json");

            var response = await _httpClient.PostAsync($"{_superNovaApiUrl}/supernova/analyze", content);
            
            if (response.IsSuccessStatusCode)
            {
                var responseJson = await response.Content.ReadAsStringAsync();
                return JsonSerializer.Deserialize<SuperNovaApiResponse>(responseJson, new JsonSerializerOptions
                {
                    PropertyNameCaseInsensitive = true
                }) ?? new SuperNovaApiResponse { Success = false, Error = "Failed to parse response" };
            }
            else
            {
                return new SuperNovaApiResponse
                {
                    Success = false,
                    Error = $"API Error: {response.StatusCode}"
                };
            }
        }

        private void AddUserMessage(string message)
        {
            var userMessage = new Border
            {
                Style = (Style)FindResource("UserMessageStyle")
            };

            var textBlock = new TextBlock
            {
                Text = message,
                Foreground = Brushes.White,
                TextWrapping = TextWrapping.Wrap,
                FontSize = 14,
                MaxWidth = 260  // Ensure text wraps properly
            };

            userMessage.Child = textBlock;
            ChatMessagesPanel.Children.Add(userMessage);

            ScrollToBottom();
        }

        private void AddSuperNovaMessage(SuperNovaRecommendation recommendation)
        {
            var superNovaMessage = new Border
            {
                Style = (Style)FindResource("SuperNovaMessageStyle")
            };

            // Create rich content for the recommendation
            var stackPanel = new StackPanel();

            if (recommendation.Action != "ERROR")
            {
                // Action and Symbol
                var actionText = new TextBlock
                {
                    Text = $"🎯 {recommendation.Action} {recommendation.Symbol}",
                    Foreground = Brushes.White,
                    FontWeight = FontWeights.Bold,
                    FontSize = 16,
                    Margin = new Thickness(0, 0, 0, 5),
                    TextWrapping = TextWrapping.Wrap,
                    MaxWidth = 280
                };
                stackPanel.Children.Add(actionText);

                // Price info
                if (recommendation.EntryPrice > 0)
                {
                    var priceText = new TextBlock
                    {
                        Text = $"📊 Entry: ${recommendation.EntryPrice:F2} | Target: ${recommendation.TargetPrice:F2} | Stop: ${recommendation.StopLoss:F2}",
                        Foreground = Brushes.LightGray,
                        FontSize = 12,
                        Margin = new Thickness(0, 0, 0, 5),
                        TextWrapping = TextWrapping.Wrap,
                        MaxWidth = 280
                    };
                    stackPanel.Children.Add(priceText);
                }

                // Confidence
                if (recommendation.Confidence > 0)
                {
                    var confidenceText = new TextBlock
                    {
                        Text = $"🎯 Confidence: {recommendation.Confidence:P0} | Success Probability: {recommendation.ProbabilityOfSuccess:P0}",
                        Foreground = Brushes.LightGreen,
                        FontSize = 12,
                        FontWeight = FontWeights.Bold,
                        Margin = new Thickness(0, 0, 0, 10),
                        TextWrapping = TextWrapping.Wrap,
                        MaxWidth = 280
                    };
                    stackPanel.Children.Add(confidenceText);
                }
            }

            // Rationale
            var rationaleText = new TextBlock
            {
                Text = recommendation.Rationale,
                Foreground = Brushes.White,
                TextWrapping = TextWrapping.Wrap,
                FontSize = 14,
                LineHeight = 18,
                MaxWidth = 280  // Ensure text wraps properly
            };
            stackPanel.Children.Add(rationaleText);

            // Add to chart button for recommendations
            if (recommendation.Action != "ERROR" && recommendation.Action != "HOLD")
            {
                var addToChartButton = new Button
                {
                    Content = "📈 Add to Chart",
                    Margin = new Thickness(0, 10, 0, 0),
                    Padding = new Thickness(10, 5, 10, 5),
                    Background = new SolidColorBrush(Color.FromRgb(0, 255, 136)),
                    Foreground = Brushes.Black,
                    BorderThickness = new Thickness(0, 0, 0, 0),
                    Style = (Style)FindResource("SendButtonStyle"),
                    Tag = recommendation
                };
                addToChartButton.Click += AddToChart_Click;
                stackPanel.Children.Add(addToChartButton);
            }

            superNovaMessage.Child = stackPanel;
            ChatMessagesPanel.Children.Add(superNovaMessage);

            ScrollToBottom();
        }

        private void AddToChart_Click(object sender, RoutedEventArgs e)
        {
            if (sender is Button button && button.Tag is SuperNovaRecommendation recommendation)
            {
                try
                {
                    // Update button immediately for responsiveness
                    button.Content = "⏳ Adding...";
                    button.IsEnabled = false;
                    
                    // Fire event to add recommendation to chart
                    RecommendationReceived?.Invoke(this, new SuperNovaRecommendationEventArgs(recommendation));
                    
                    // Add visual feedback with animation
                    Dispatcher.BeginInvoke(new Action(() =>
                    {
                        button.Content = "✅ Added to Chart";
                        button.Background = new SolidColorBrush(Color.FromRgb(39, 174, 96)); // Success green
                        button.Foreground = Brushes.White;
                        
                        // Log the chart addition
                        AddSystemMessage($"📈 {recommendation.Symbol} {recommendation.Action} trade added to chart with entry at ${recommendation.EntryPrice:F2}");
                    }), System.Windows.Threading.DispatcherPriority.Background);
                }
                catch (Exception ex)
                {
                    // Handle errors gracefully
                    button.Content = "❌ Error";
                    button.Background = new SolidColorBrush(Color.FromRgb(231, 76, 60)); // Error red
                    AddSystemMessage($"⚠️ Error adding to chart: {ex.Message}");
                }
            }
        }

        private void SetProcessingState(bool isProcessing)
        {
            _isProcessing = isProcessing;
            
            Dispatcher.Invoke(() =>
            {
                LoadingOverlay.Visibility = isProcessing ? Visibility.Visible : Visibility.Collapsed;
                TypingIndicator.Visibility = isProcessing ? Visibility.Visible : Visibility.Collapsed;
                OnPropertyChanged(nameof(CanSendMessage));
            });
        }

        private void ScrollToBottom()
        {
            Dispatcher.BeginInvoke(new Action(() =>
            {
                ChatScrollViewer.ScrollToEnd();
            }), DispatcherPriority.Background);
        }

        private async void UpdateConnectionStatus()
        {
            try
            {
                var response = await _httpClient.GetAsync($"{_superNovaApiUrl}/supernova/status");
                _isConnected = response.IsSuccessStatusCode;
            }
            catch
            {
                _isConnected = false;
            }

            Dispatcher.Invoke(() =>
            {
                if (_isConnected)
                {
                    ConnectionStatus.Text = "🟢 SuperNova Online";
                    ConnectionStatus.Foreground = (SolidColorBrush)FindResource("SuperNovaGreen");
                }
                else
                {
                    ConnectionStatus.Text = "🔴 SuperNova Offline";
                    ConnectionStatus.Foreground = Brushes.Red;
                }
            });
        }

        private void ShowOptionsMenu()
        {
            var contextMenu = new ContextMenu();
            
            var clearChat = new MenuItem { Header = "🗑️ Clear Chat" };
            clearChat.Click += (s, e) => 
            {
                ChatMessagesPanel.Children.Clear();
                AddWelcomeMessage();
            };
            
            var checkConnection = new MenuItem { Header = "🔄 Check Connection" };
            checkConnection.Click += async (s, e) => await Task.Run(UpdateConnectionStatus);
            
            var about = new MenuItem { Header = "ℹ️ About SuperNova" };
            about.Click += (s, e) => MessageBox.Show(
                "SuperNova AI Advisor v2.0.0\n\nYour personal billionaire trading mentor.\nPowered by advanced AI and decades of market wisdom.",
                "About SuperNova",
                MessageBoxButton.OK,
                MessageBoxImage.Information);
            
            contextMenu.Items.Add(clearChat);
            contextMenu.Items.Add(checkConnection);
            contextMenu.Items.Add(new Separator());
            contextMenu.Items.Add(about);
            
            contextMenu.PlacementTarget = OptionsButton;
            contextMenu.IsOpen = true;
        }

        private void AddWelcomeMessage()
        {
            var welcomeMessage = new Border
            {
                Style = (Style)FindResource("SuperNovaMessageStyle")
            };

            var textBlock = new TextBlock
            {
                Text = "👋 Hey there! I'm SuperNova, your AI trading mentor. Ask me anything about markets, get stock recommendations, or just chat about trading strategies!",
                Foreground = Brushes.White,
                TextWrapping = TextWrapping.Wrap,
                FontSize = 14
            };

            welcomeMessage.Child = textBlock;
            ChatMessagesPanel.Children.Add(welcomeMessage);
        }
        
        /// <summary>
        /// Add system feedback message to chat
        /// </summary>
        private void AddSystemMessage(string message)
        {
            var systemMessage = new Border
            {
                Background = new SolidColorBrush(Color.FromArgb(128, 70, 130, 180)), // Semi-transparent steel blue
                CornerRadius = new CornerRadius(8),
                Padding = new Thickness(10),
                Margin = new Thickness(10, 5, 50, 5),
                HorizontalAlignment = HorizontalAlignment.Left,
                MaxWidth = 300
            };

            var textBlock = new TextBlock
            {
                Text = message,
                Foreground = Brushes.White,
                TextWrapping = TextWrapping.Wrap,
                FontSize = 12,
                FontStyle = FontStyles.Italic,
                MaxWidth = 280
            };

            systemMessage.Child = textBlock;
            ChatMessagesPanel.Children.Add(systemMessage);
            
            ScrollToBottom();
        }

        #endregion

        #region INotifyPropertyChanged

        protected virtual void OnPropertyChanged([System.Runtime.CompilerServices.CallerMemberName] string? propertyName = null)
        {
            PropertyChanged?.Invoke(this, new PropertyChangedEventArgs(propertyName));
        }

        #endregion

        #region Cleanup

        private void SuperNovaChat_Unloaded(object sender, RoutedEventArgs e)
        {
            _httpClient?.Dispose();
        }

        #endregion
    }

    #region Data Classes

    /// <summary>
    /// SuperNova API Response
    /// </summary>
    public class SuperNovaApiResponse
    {
        public bool Success { get; set; }
        public SuperNovaRecommendation? Recommendation { get; set; }
        public string? Error { get; set; }
        public int AnalysisTimeMs { get; set; }
    }

    /// <summary>
    /// SuperNova Recommendation
    /// </summary>
    public class SuperNovaRecommendation
    {
        public string Action { get; set; } = "";
        public double Confidence { get; set; }
        public string Symbol { get; set; } = "";
        public string AssetClass { get; set; } = "";
        public double EntryPrice { get; set; }
        public double TargetPrice { get; set; }
        public double StopLoss { get; set; }
        public double PositionSizePercent { get; set; }
        public double ProbabilityOfSuccess { get; set; }
        public double ExpectedReturn { get; set; }
        public double MaxDrawdownRisk { get; set; }
        public string HoldingPeriod { get; set; } = "";
        public string Rationale { get; set; } = "";
        public List<string> KeyFactors { get; set; } = new List<string>();
        public List<string> RiskWarnings { get; set; } = new List<string>();
        public string MarketContext { get; set; } = "";
        public string Timestamp { get; set; } = "";
        public int AnalysisDurationMs { get; set; }
    }

    /// <summary>
    /// Event arguments for SuperNova recommendations
    /// </summary>
    public class SuperNovaRecommendationEventArgs : EventArgs
    {
        public SuperNovaRecommendation Recommendation { get; }

        public SuperNovaRecommendationEventArgs(SuperNovaRecommendation recommendation)
        {
            Recommendation = recommendation;
        }
    }

    #endregion
}
