using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;

namespace NovaSignalDesktop
{
    public partial class NovaVault : UserControl
    {
        private List<ApiKeyData> _apiKeys = new List<ApiKeyData>();
        private List<ApiKeyData> _filteredKeys = new List<ApiKeyData>();
        private ApiKeyData? _selectedKey = null;
        private ProviderData? _selectedProvider = null;
        private readonly string _dataFilePath = "novavault_keys.dat";
        private readonly string _apiKeysPath = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "NovaSignal", "novavault_keys.dat");
        
        // Comprehensive provider data
        private readonly List<ProviderData> _providers = new List<ProviderData>
        {
            // LLM Providers
            new ProviderData
            {
                Name = "Anthropic Claude",
                Icon = "🧠",
                Category = "LLM",
                Pricing = "Paid",
                Website = "https://console.anthropic.com/",
                Description = "Advanced AI assistant used by SuperNova for financial analysis",
                KeyHint = "Starts with 'sk-ant-'"
            },
            new ProviderData
            {
                Name = "OpenAI",
                Icon = "🤖",
                Category = "LLM", 
                Pricing = "Paid",
                Website = "https://platform.openai.com/api-keys",
                Description = "GPT models for FinRobot integration and general AI tasks",
                KeyHint = "Starts with 'sk-'"
            },
            new ProviderData
            {
                Name = "Groq",
                Icon = "⚡",
                Category = "LLM",
                Pricing = "Freemium",
                Website = "https://console.groq.com/keys",
                Description = "Ultra-fast AI inference with generous free tier",
                KeyHint = "API key format varies"
            },
            new ProviderData
            {
                Name = "Google Gemini",
                Icon = "♊",
                Category = "LLM",
                Pricing = "Freemium",
                Website = "https://aistudio.google.com/app/apikey",
                Description = "Google's advanced AI model with free quota",
                KeyHint = "Starts with 'AI'"
            },
            
            // Financial Data Providers
            new ProviderData
            {
                Name = "Polygon.io",
                Icon = "📊",
                Category = "Financial Data",
                Pricing = "Freemium",
                Website = "https://polygon.io/dashboard/api-keys",
                Description = "Real-time and historical market data for stocks, options, forex",
                KeyHint = "Alphanumeric key"
            },
            new ProviderData
            {
                Name = "Finnhub",
                Icon = "📈",
                Category = "Financial Data", 
                Pricing = "Freemium",
                Website = "https://finnhub.io/dashboard",
                Description = "Financial data, earnings, and market news API",
                KeyHint = "Alphanumeric key"
            },
            new ProviderData
            {
                Name = "Alpha Vantage",
                Icon = "🅰️",
                Category = "Financial Data",
                Pricing = "Freemium", 
                Website = "https://www.alphavantage.co/support/#api-key",
                Description = "Free financial APIs with technical indicators",
                KeyHint = "16-character alphanumeric"
            },
            new ProviderData
            {
                Name = "Financial Modeling Prep",
                Icon = "💼",
                Category = "Financial Data",
                Pricing = "Freemium",
                Website = "https://site.financialmodelingprep.com/developer/docs",
                Description = "Financial statements, ratios, and company data",
                KeyHint = "32-character key"
            },
            new ProviderData
            {
                Name = "IEX Cloud",
                Icon = "🏛️",
                Category = "Financial Data",
                Pricing = "Freemium",
                Website = "https://iexcloud.io/console/tokens",
                Description = "US market data with sandbox environment",
                KeyHint = "Starts with 'pk_' or 'sk_'"
            },
            new ProviderData
            {
                Name = "Twelve Data",
                Icon = "🌐",
                Category = "Financial Data",
                Pricing = "Freemium", 
                Website = "https://twelvedata.com/account/api",
                Description = "Global market data covering 60+ countries",
                KeyHint = "Alphanumeric key"
            },
            new ProviderData
            {
                Name = "Quandl",
                Icon = "📉",
                Category = "Financial Data",
                Pricing = "Freemium",
                Website = "https://www.quandl.com/tools/api",
                Description = "Economic and financial datasets",
                KeyHint = "20-character key"
            },
            
            // Trading/Broker APIs
            new ProviderData
            {
                Name = "Alpaca Markets",
                Icon = "🦙",
                Category = "Trading",
                Pricing = "Free",
                Website = "https://app.alpaca.markets/paper/dashboard/overview",
                Description = "Commission-free trading API with paper trading",
                KeyHint = "Two keys: API Key + Secret"
            },
            new ProviderData
            {
                Name = "Interactive Brokers",
                Icon = "🏦",
                Category = "Trading",
                Pricing = "Paid",
                Website = "https://www.interactivebrokers.com/en/index.php?f=5041",
                Description = "Professional trading platform with API access",
                KeyHint = "Account-based authentication"
            },
            new ProviderData
            {
                Name = "TD Ameritrade",
                Icon = "🏛️",
                Category = "Trading", 
                Pricing = "Free",
                Website = "https://developer.tdameritrade.com/",
                Description = "Trading API from major US broker",
                KeyHint = "OAuth-based authentication"
            },
            
            // Crypto Exchanges
            new ProviderData
            {
                Name = "Binance",
                Icon = "🟡",
                Category = "Crypto",
                Pricing = "Free",
                Website = "https://www.binance.com/en/my/settings/api-management",
                Description = "World's largest crypto exchange API",
                KeyHint = "API Key + Secret Key pair"
            },
            new ProviderData
            {
                Name = "Coinbase Pro",
                Icon = "🔵", 
                Category = "Crypto",
                Pricing = "Free",
                Website = "https://pro.coinbase.com/profile/api",
                Description = "Professional crypto trading platform",
                KeyHint = "API Key + Secret + Passphrase"
            },
            new ProviderData
            {
                Name = "Kraken",
                Icon = "🐙",
                Category = "Crypto",
                Pricing = "Free", 
                Website = "https://www.kraken.com/u/security/api",
                Description = "Secure crypto exchange with advanced trading",
                KeyHint = "API Key + Private Key"
            },
            new ProviderData
            {
                Name = "Bybit", 
                Icon = "🟠",
                Category = "Crypto",
                Pricing = "Free",
                Website = "https://www.bybit.com/app/user/api-management",
                Description = "Crypto derivatives trading platform",
                KeyHint = "API Key + Secret"
            },
            
            // News & Sentiment
            new ProviderData
            {
                Name = "NewsAPI",
                Icon = "📰",
                Category = "News",
                Pricing = "Freemium",
                Website = "https://newsapi.org/register",
                Description = "Breaking news and headlines from global sources",
                KeyHint = "32-character alphanumeric"
            },
            new ProviderData
            {
                Name = "Alpha Vantage News",
                Icon = "📃",
                Category = "News",
                Pricing = "Free",
                Website = "https://www.alphavantage.co/support/#support",
                Description = "Financial news and sentiment data",
                KeyHint = "Same as Alpha Vantage API key"
            },
            
            // Cloud Services
            new ProviderData
            {
                Name = "AWS",
                Icon = "☁️",
                Category = "Cloud Services",
                Pricing = "Paid",
                Website = "https://console.aws.amazon.com/iam/home#/security_credentials",
                Description = "Amazon Web Services for cloud computing",
                KeyHint = "Access Key + Secret Access Key"
            },
            new ProviderData
            {
                Name = "Google Cloud",
                Icon = "🌩️",
                Category = "Cloud Services", 
                Pricing = "Freemium",
                Website = "https://console.cloud.google.com/apis/credentials",
                Description = "Google Cloud Platform services",
                KeyHint = "JSON service account key"
            },
            new ProviderData
            {
                Name = "Microsoft Azure",
                Icon = "🔷",
                Category = "Cloud Services",
                Pricing = "Freemium",
                Website = "https://portal.azure.com/",
                Description = "Microsoft cloud computing platform",
                KeyHint = "Multiple key formats"
            }
        };

        private List<ProviderData> _filteredProviders = new List<ProviderData>();
        private readonly Dictionary<string, string> _serviceIcons = new Dictionary<string, string>
        {
            { "claude", "🧠" }, { "anthropic", "🧠" },
            { "openai", "🤖" }, { "gpt", "🤖" },
            { "groq", "⚡" },
            { "google", "🟢" }, { "gemini", "💎" },
            { "cohere", "🔮" },
            { "perplexity", "🔍" },
            { "polygon", "📊" },
            { "finnhub", "📈" },
            { "alpha vantage", "📉" },
            { "quandl", "📋" },
            { "iex", "💹" },
            { "yahoo", "🟣" },
            { "alpaca", "🦙" },
            { "interactive brokers", "🏦" },
            { "td ameritrade", "🏛️" },
            { "coinbase", "🟠" },
            { "binance", "🟡" },
            { "kraken", "🐙" },
            { "bybit", "⚫" },
            { "newsapi", "📰" },
            { "seeking alpha", "📊" },
            { "aws", "🟧" },
            { "azure", "🔷" },
            { "default", "🔑" }
        };

        public NovaVault()
        {
            InitializeComponent();
            LoadApiKeys();
            // Delay filtering until after the UI is fully loaded
            Loaded += (s, e) => FilterProviders();
        }

        private void AddKeyButton_Click(object sender, RoutedEventArgs e)
        {
            var dialog = new AddEditKeyDialog();
            if (dialog.ShowDialog() == true)
            {
                var newKey = new ApiKeyData
                {
                    Id = Guid.NewGuid().ToString(),
                    Name = dialog.KeyName,
                    Key = dialog.ApiKey,
                    Category = dialog.Category,
                    Description = dialog.Description,
                    Url = dialog.ApiUrl,
                    CreatedAt = DateTime.Now,
                    UpdatedAt = DateTime.Now
                };
                
                _apiKeys.Add(newKey);
                SaveApiKeys();
                FilterKeys();
            }
        }

        private void EditButton_Click(object sender, RoutedEventArgs e)
        {
            if (_selectedKey == null) return;
            
            var dialog = new AddEditKeyDialog(_selectedKey);
            if (dialog.ShowDialog() == true)
            {
                _selectedKey.Name = dialog.KeyName;
                _selectedKey.Key = dialog.ApiKey;
                _selectedKey.Category = dialog.Category;
                _selectedKey.Description = dialog.Description;
                _selectedKey.Url = dialog.ApiUrl;
                _selectedKey.UpdatedAt = DateTime.Now;
                
                SaveApiKeys();
                FilterKeys();
                ShowKeyDetails(_selectedKey);
            }
        }

        private void DeleteButton_Click(object sender, RoutedEventArgs e)
        {
            if (_selectedKey == null) return;
            
            var result = MessageBox.Show($"Are you sure you want to delete '{_selectedKey.Name}'?\n\nThis action cannot be undone.",
                                       "Confirm Delete", MessageBoxButton.YesNo, MessageBoxImage.Warning);
            
            if (result == MessageBoxResult.Yes)
            {
                _apiKeys.Remove(_selectedKey);
                SaveApiKeys();
                FilterKeys();
                ShowEmptyState();
            }
        }

        private void CopyButton_Click(object sender, RoutedEventArgs e)
        {
            if (_selectedKey != null)
            {
                Clipboard.SetText(_selectedKey.Key);
                MessageBox.Show("API key copied to clipboard!", "Copied", MessageBoxButton.OK, MessageBoxImage.Information);
            }
        }

        private void ShowHideButton_Click(object sender, RoutedEventArgs e)
        {
            if (_selectedKey == null) return;
            
            if (ShowHideButton.Content.ToString()?.Contains("Show") == true)
            {
                KeyDisplay.Text = _selectedKey.Key;
                ShowHideButton.Content = "👁️ Hide";
            }
            else
            {
                KeyDisplay.Text = MaskApiKey(_selectedKey.Key);
                ShowHideButton.Content = "👁️ Show";
            }
        }

        private void SearchBox_GotFocus(object sender, RoutedEventArgs e)
        {
            if (SearchBox.Text == "🔍 Search keys...")
            {
                SearchBox.Text = "";
                SearchBox.FontStyle = FontStyles.Normal;
            }
        }

        private void SearchBox_LostFocus(object sender, RoutedEventArgs e)
        {
            if (string.IsNullOrWhiteSpace(SearchBox.Text))
            {
                SearchBox.Text = "🔍 Search keys...";
                SearchBox.FontStyle = FontStyles.Italic;
            }
        }

        private void SearchBox_TextChanged(object sender, TextChangedEventArgs e)
        {
            if (ProviderListPanel != null && SearchBox.Text != "🔍 Search keys...")
            {
                FilterProviders();
            }
        }

        private void CategoryFilter_SelectionChanged(object sender, SelectionChangedEventArgs e)
        {
            if (ProviderListPanel != null)
                FilterProviders();
        }

        private void FilterProviders()
        {
            var searchTerm = SearchBox.Text == "🔍 Search keys..." ? "" : SearchBox.Text?.ToLower() ?? "";
            var selectedCategory = ((ComboBoxItem)CategoryFilter.SelectedItem)?.Content?.ToString();
            
            _filteredProviders = _providers.Where(provider =>
            {
                var matchesSearch = string.IsNullOrEmpty(searchTerm) ||
                                  provider.Name.ToLower().Contains(searchTerm) ||
                                  provider.Category.ToLower().Contains(searchTerm) ||
                                  provider.Description.ToLower().Contains(searchTerm);
                
                var matchesCategory = selectedCategory == "All Categories" ||
                                    provider.Category == selectedCategory;
                
                return matchesSearch && matchesCategory;
            }).ToList();
            
            RefreshProviderList();
        }

        private void RefreshProviderList()
        {
            ProviderListPanel.Children.Clear();
            
            foreach (var provider in _filteredProviders)
            {
                var providerCard = CreateProviderCard(provider);
                ProviderListPanel.Children.Add(providerCard);
            }
            
            if (!_filteredProviders.Any())
            {
                var emptyLabel = new TextBlock
                {
                    Text = "No providers found",
                    Foreground = System.Windows.Media.Brushes.Gray,
                    HorizontalAlignment = HorizontalAlignment.Center,
                    Margin = new Thickness(0, 50, 0, 0)
                };
                ProviderListPanel.Children.Add(emptyLabel);
            }
        }

        private Border CreateProviderCard(ProviderData providerData)
        {
            var card = new Border
            {
                Background = System.Windows.Media.Brushes.Transparent,
                BorderBrush = new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0x30, 0x36, 0x3D)),
                BorderThickness = new Thickness(1),
                CornerRadius = new CornerRadius(8),
                Margin = new Thickness(0, 0, 0, 10),
                Padding = new Thickness(15, 10, 15, 10),
                Cursor = Cursors.Hand
            };
            
            var stackPanel = new StackPanel { Orientation = Orientation.Horizontal };
            
            // Service icon
            var icon = new TextBlock
            {
                Text = providerData.Icon,
                FontSize = 20,
                Margin = new Thickness(0, 0, 10, 0),
                VerticalAlignment = VerticalAlignment.Center
            };
            
            // Text info
            var textStack = new StackPanel();
            var nameText = new TextBlock
            {
                Text = providerData.Name,
                FontWeight = FontWeights.Bold,
                Foreground = new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0xE6, 0xED, 0xF3)),
                FontSize = 14
            };
            
            var infoStack = new StackPanel { Orientation = Orientation.Horizontal };
            var categoryText = new TextBlock
            {
                Text = providerData.Category,
                Foreground = System.Windows.Media.Brushes.Gray,
                FontSize = 11,
                Margin = new Thickness(0, 0, 10, 0)
            };
            
            var pricingText = new TextBlock
            {
                Text = providerData.Pricing,
                FontSize = 11,
                FontWeight = FontWeights.Bold,
                Foreground = providerData.Pricing == "Free" ? 
                    new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0x10, 0xB9, 0x81)) :
                    providerData.Pricing == "Freemium" ?
                    new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0xF5, 0x9E, 0x0B)) :
                    new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0xEF, 0x44, 0x44))
            };
            
            infoStack.Children.Add(categoryText);
            infoStack.Children.Add(pricingText);
            
            textStack.Children.Add(nameText);
            textStack.Children.Add(infoStack);
            
            stackPanel.Children.Add(icon);
            stackPanel.Children.Add(textStack);
            card.Child = stackPanel;
            
            // Click handler
            card.MouseLeftButtonUp += (s, e) => SelectProvider(providerData);
            
            return card;
        }

        private void SelectProvider(ProviderData providerData)
        {
            _selectedProvider = providerData;
            ShowProviderDetails(providerData);
        }

        private void ShowProviderDetails(ProviderData providerData)
        {
            EmptyStatePanel.Visibility = Visibility.Collapsed;
            DetailsScrollViewer.Visibility = Visibility.Visible;
            
            // Show provider buttons, hide key management buttons
            GetKeyButton.Visibility = Visibility.Visible;
            AddKeyButton2.Visibility = Visibility.Visible;
            EditButton.Visibility = Visibility.Collapsed;
            DeleteButton.Visibility = Visibility.Collapsed;
            
            ServiceIcon.Text = providerData.Icon;
            ServiceName.Text = providerData.Name;
            CategoryText.Text = providerData.Category;
            
            // Set pricing badge color
            PricingText.Text = providerData.Pricing;
            PricingBadge.Background = providerData.Pricing == "Free" ? 
                new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0x10, 0xB9, 0x81)) :
                providerData.Pricing == "Freemium" ?
                new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0xF5, 0x9E, 0x0B)) :
                new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0xEF, 0x44, 0x44));
            
            // Hide API key section for provider view
            KeyDisplay.Text = "Click 'Add Key' to store your API key";
            ShowHideButton.Content = "👁️ Show";
            
            // Description
            if (!string.IsNullOrWhiteSpace(providerData.Description))
            {
                DescriptionText.Text = providerData.Description;
                DescriptionBorder.Visibility = Visibility.Visible;
            }
            else
            {
                DescriptionBorder.Visibility = Visibility.Collapsed;
            }
            
            // Website
            if (!string.IsNullOrWhiteSpace(providerData.Website))
            {
                WebsiteText.Text = providerData.Website;
                WebsiteBorder.Visibility = Visibility.Visible;
            }
            else
            {
                WebsiteBorder.Visibility = Visibility.Collapsed;
            }
            
            // Key hint
            if (!string.IsNullOrWhiteSpace(providerData.KeyHint))
            {
                KeyHintText.Text = providerData.KeyHint;
                KeyHintBorder.Visibility = Visibility.Visible;
            }
            else
            {
                KeyHintBorder.Visibility = Visibility.Collapsed;
            }
            
            // Hide URL section in provider view
            UrlBorder.Visibility = Visibility.Collapsed;
            
            // Metadata
            CreatedText.Text = $"Provider: {providerData.Name}";
            UpdatedText.Text = $"Pricing: {providerData.Pricing} service";
        }

        private void ShowEmptyState()
        {
            DetailsScrollViewer.Visibility = Visibility.Collapsed;
            EmptyStatePanel.Visibility = Visibility.Visible;
            _selectedKey = null;
        }

        private string GetServiceIcon(string name, string category)
        {
            var searchText = $"{name} {category}".ToLower();
            
            foreach (var kvp in _serviceIcons)
            {
                if (searchText.Contains(kvp.Key))
                    return kvp.Value;
            }
            
            return _serviceIcons["default"];
        }

        private string MaskApiKey(string key)
        {
            if (string.IsNullOrEmpty(key) || key.Length < 8)
                return key;
                
            var visibleStart = Math.Min(8, key.Length / 2);
            var visibleEnd = Math.Min(5, key.Length / 4);
            var hiddenCount = key.Length - visibleStart - visibleEnd;
            
            return $"{key.Substring(0, visibleStart)}{"•".PadRight(hiddenCount, '•')}{key.Substring(key.Length - visibleEnd)}";
        }

        private void SaveApiKeys()
        {
            try
            {
                var json = JsonSerializer.Serialize(_apiKeys, new JsonSerializerOptions { WriteIndented = true });
                var encrypted = ProtectedData.Protect(Encoding.UTF8.GetBytes(json), null, DataProtectionScope.CurrentUser);
                File.WriteAllBytes(_dataFilePath, encrypted);
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Error saving API keys: {ex.Message}", "Error", MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void FilterKeys()
        {
            var searchText = SearchBox.Text.ToLower();
            var selectedCategory = CategoryFilter.SelectedItem?.ToString();
            
            if (searchText == "🔍 search keys...")
                searchText = "";
            
            _filteredKeys = _apiKeys.Where(key => 
                (string.IsNullOrEmpty(searchText) || 
                 key.Name.ToLower().Contains(searchText) ||
                 key.Description?.ToLower().Contains(searchText) == true) &&
                (selectedCategory == "All Categories" || key.Category == selectedCategory)
            ).ToList();
            
            UpdateKeysList();
        }

        private void UpdateKeysList()
        {
            ProviderListPanel.Children.Clear();
            
            // Add stored keys first
            foreach (var key in _filteredKeys)
            {
                var keyCard = CreateKeyCard(key);
                ProviderListPanel.Children.Add(keyCard);
            }
            
            // Add providers based on filter
            var searchText = SearchBox.Text.ToLower();
            if (searchText == "🔍 search keys...")
                searchText = "";
            
            var selectedCategory = CategoryFilter.SelectedItem?.ToString();
            var filteredProviders = _providers.Where(provider =>
                (string.IsNullOrEmpty(searchText) || 
                 provider.Name.ToLower().Contains(searchText) ||
                 provider.Description.ToLower().Contains(searchText)) &&
                (selectedCategory == "All Categories" || provider.Category == selectedCategory)
            ).ToList();
            
            foreach (var provider in filteredProviders)
            {
                var providerCard = CreateProviderCard(provider);
                ProviderListPanel.Children.Add(providerCard);
            }
        }

        private Border CreateKeyCard(ApiKeyData key)
        {
            var border = new Border
            {
                Background = new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0x21, 0x26, 0x2d)),
                CornerRadius = new CornerRadius(8),
                Padding = new Thickness(15),
                Margin = new Thickness(0, 0, 0, 10),
                Cursor = Cursors.Hand
            };

            var stackPanel = new StackPanel();
            
            var nameBlock = new TextBlock
            {
                Text = key.Name,
                FontWeight = FontWeights.Bold,
                FontSize = 14,
                Foreground = System.Windows.Media.Brushes.White,
                Margin = new Thickness(0, 0, 0, 5)
            };
            
            var categoryBlock = new TextBlock
            {
                Text = key.Category,
                FontSize = 12,
                Foreground = new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0x8B, 0x94, 0x9E))
            };

            stackPanel.Children.Add(nameBlock);
            stackPanel.Children.Add(categoryBlock);
            border.Child = stackPanel;

            border.MouseLeftButtonUp += (s, e) => 
            {
                _selectedKey = key;
                _selectedProvider = null;
                ShowKeyDetails(key);
            };

            return border;
        }

        private void ShowKeyDetails(ApiKeyData key)
        {
            EmptyStatePanel.Visibility = Visibility.Collapsed;
            DetailsScrollViewer.Visibility = Visibility.Visible;
            
            // Show key management buttons, hide provider buttons
            GetKeyButton.Visibility = Visibility.Collapsed;
            AddKeyButton2.Visibility = Visibility.Collapsed;
            EditButton.Visibility = Visibility.Visible;
            DeleteButton.Visibility = Visibility.Visible;
            
            ServiceIcon.Text = GetServiceIcon(key.Name, key.Category);
            ServiceName.Text = key.Name;
            CategoryText.Text = key.Category;
            
            // Set category badge color (neutral for stored keys)
            PricingText.Text = "Stored";
            PricingBadge.Background = new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0x6B, 0x72, 0x80));
            
            // Show API key
            KeyDisplay.Text = string.IsNullOrEmpty(key.Key) ? "No key stored" : MaskApiKey(key.Key);
            ShowHideButton.Content = "👁️ Show";
            
            // Description
            if (!string.IsNullOrWhiteSpace(key.Description))
            {
                DescriptionText.Text = key.Description;
                DescriptionBorder.Visibility = Visibility.Visible;
            }
            else
            {
                DescriptionBorder.Visibility = Visibility.Collapsed;
            }
            
            // URL
            if (!string.IsNullOrWhiteSpace(key.Url))
            {
                UrlText.Text = key.Url;
                UrlBorder.Visibility = Visibility.Visible;
            }
            else
            {
                UrlBorder.Visibility = Visibility.Collapsed;
            }
            
            // Hide website and key hint for stored keys
            WebsiteBorder.Visibility = Visibility.Collapsed;
            KeyHintBorder.Visibility = Visibility.Collapsed;
            
            // Metadata
            CreatedText.Text = $"Created: {key.CreatedAt:MMM dd, yyyy}";
            UpdatedText.Text = $"Updated: {key.UpdatedAt:MMM dd, yyyy}";
        }

        private void LoadApiKeys()
        {
            try
            {
                if (File.Exists(_dataFilePath))
                {
                    var encrypted = File.ReadAllBytes(_dataFilePath);
                    var decrypted = ProtectedData.Unprotect(encrypted, null, DataProtectionScope.CurrentUser);
                    var json = Encoding.UTF8.GetString(decrypted);
                    _apiKeys = JsonSerializer.Deserialize<List<ApiKeyData>>(json) ?? new List<ApiKeyData>();
                }
                else
                {
                    // Add some default providers for the user to populate
                    _apiKeys = new List<ApiKeyData>
                    {
                        new ApiKeyData 
                        { 
                            Id = Guid.NewGuid().ToString(),
                            Name = "Anthropic Claude",
                            Key = "",
                            Category = "LLM",
                            Description = "Used by SuperNova for financial analysis",
                            Url = "https://console.anthropic.com/",
                            CreatedAt = DateTime.Now,
                            UpdatedAt = DateTime.Now
                        },
                        new ApiKeyData 
                        { 
                            Id = Guid.NewGuid().ToString(),
                            Name = "OpenAI",
                            Key = "",
                            Category = "LLM",
                            Description = "Optional LLM provider for FinRobot",
                            Url = "https://platform.openai.com/api-keys",
                            CreatedAt = DateTime.Now,
                            UpdatedAt = DateTime.Now
                        },
                        new ApiKeyData 
                        { 
                            Id = Guid.NewGuid().ToString(),
                            Name = "Polygon.io",
                            Key = "",
                            Category = "Financial Data",
                            Description = "Stock market data and financial information",
                            Url = "https://polygon.io/dashboard/api-keys",
                            CreatedAt = DateTime.Now,
                            UpdatedAt = DateTime.Now
                        },
                        new ApiKeyData 
                        { 
                            Id = Guid.NewGuid().ToString(),
                            Name = "Finnhub",
                            Key = "",
                            Category = "Financial Data",
                            Description = "Market data and financial metrics",
                            Url = "https://finnhub.io/dashboard",
                            CreatedAt = DateTime.Now,
                            UpdatedAt = DateTime.Now
                        }
                    };
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Error loading API keys: {ex.Message}", "Error", MessageBoxButton.OK, MessageBoxImage.Error);
                _apiKeys = new List<ApiKeyData>();
            }
        }

        private void GetKeyButton_Click(object sender, RoutedEventArgs e)
        {
            if (_selectedProvider != null && !string.IsNullOrEmpty(_selectedProvider.Website))
            {
                try
                {
                    System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                    {
                        FileName = _selectedProvider.Website,
                        UseShellExecute = true
                    });
                }
                catch (Exception ex)
                {
                    MessageBox.Show($"Unable to open website: {ex.Message}", "Error", 
                                    MessageBoxButton.OK, MessageBoxImage.Warning);
                }
            }
        }

        private void WebsiteText_Click(object sender, MouseButtonEventArgs e)
        {
            if (_selectedProvider != null && !string.IsNullOrEmpty(_selectedProvider.Website))
            {
                try
                {
                    System.Diagnostics.Process.Start(new System.Diagnostics.ProcessStartInfo
                    {
                        FileName = _selectedProvider.Website,
                        UseShellExecute = true
                    });
                }
                catch (Exception ex)
                {
                    MessageBox.Show($"Unable to open website: {ex.Message}", "Error", 
                                    MessageBoxButton.OK, MessageBoxImage.Warning);
                }
            }
        }

        private void AddKeyFromProvider_Click(object sender, RoutedEventArgs e)
        {
            if (_selectedProvider == null) return;

            var dialog = new AddEditKeyDialog();
            dialog.Owner = Window.GetWindow(this);
            
            // Pre-populate the dialog with provider information
            dialog.PreFillFromProvider(_selectedProvider);
            
            if (dialog.ShowDialog() == true)
            {
                var newKey = new ApiKeyData
                {
                    Id = Guid.NewGuid().ToString(),
                    Name = dialog.KeyName,
                    Key = dialog.ApiKey,
                    Category = dialog.Category,
                    Description = dialog.Description,
                    Url = dialog.ApiUrl,
                    CreatedAt = DateTime.Now,
                    UpdatedAt = DateTime.Now
                };

                _apiKeys.Add(newKey);
                SaveApiKeys();
                FilterKeys();

                MessageBox.Show($"{_selectedProvider.Name} API key added successfully!", 
                               "Success", MessageBoxButton.OK, MessageBoxImage.Information);
            }
        }
    }

    public class ApiKeyData
    {
        public string Id { get; set; } = string.Empty;
        public string Name { get; set; } = string.Empty;
        public string Key { get; set; } = string.Empty;
        public string Category { get; set; } = "Development";
        public string? Description { get; set; }
        public string? Url { get; set; }
        public DateTime CreatedAt { get; set; }
        public DateTime UpdatedAt { get; set; }
    }

    public class ProviderData
    {
        public string Name { get; set; } = string.Empty;
        public string Icon { get; set; } = "🔑";
        public string Category { get; set; } = string.Empty;
        public string Pricing { get; set; } = string.Empty;
        public string Website { get; set; } = string.Empty;
        public string Description { get; set; } = string.Empty;
        public string KeyHint { get; set; } = string.Empty;
    }

    public class AddEditKeyDialog : Window
    {
        public string KeyName { get; private set; } = string.Empty;
        public string ApiKey { get; private set; } = string.Empty;
        public string Category { get; private set; } = "Development";
        public string Description { get; private set; } = string.Empty;
        public string ApiUrl { get; private set; } = string.Empty;

        private TextBox _nameBox = null!;
        private TextBox _keyBox = null!;
        private ComboBox _categoryBox = null!;
        private TextBox _descriptionBox = null!;
        private TextBox _urlBox = null!;

        public AddEditKeyDialog(ApiKeyData? existingKey = null)
        {
            Title = existingKey == null ? "Add New API Key" : "Edit API Key";
            Width = 500;
            Height = 400;
            WindowStartupLocation = WindowStartupLocation.CenterOwner;
            Background = new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0x0D, 0x11, 0x17));
            
            CreateUI(existingKey);
        }

        private void CreateUI(ApiKeyData? existingKey)
        {
            var mainGrid = new Grid { Margin = new Thickness(20) };
            mainGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            mainGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            mainGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            mainGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            mainGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            mainGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });
            mainGrid.RowDefinitions.Add(new RowDefinition { Height = new GridLength(1, GridUnitType.Star) });
            mainGrid.RowDefinitions.Add(new RowDefinition { Height = GridLength.Auto });

            // Name
            var nameLabel = new TextBlock { Text = "Service Name", Foreground = System.Windows.Media.Brushes.White, Margin = new Thickness(0, 0, 0, 5) };
            _nameBox = new TextBox { Text = existingKey?.Name ?? "", Margin = new Thickness(0, 0, 0, 15) };
            Grid.SetRow(nameLabel, 0);
            Grid.SetRow(_nameBox, 1);

            // Key
            var keyLabel = new TextBlock { Text = "API Key", Foreground = System.Windows.Media.Brushes.White, Margin = new Thickness(0, 0, 0, 5) };
            _keyBox = new TextBox { Text = existingKey?.Key ?? "", Margin = new Thickness(0, 0, 0, 15) };
            Grid.SetRow(keyLabel, 2);
            Grid.SetRow(_keyBox, 3);

            // Category
            var categoryLabel = new TextBlock { Text = "Category", Foreground = System.Windows.Media.Brushes.White, Margin = new Thickness(0, 0, 0, 5) };
            _categoryBox = new ComboBox { Margin = new Thickness(0, 0, 0, 15) };
            _categoryBox.Items.Add("LLM");
            _categoryBox.Items.Add("Financial Data");
            _categoryBox.Items.Add("Cloud Services");
            _categoryBox.Items.Add("Development");
            _categoryBox.SelectedItem = existingKey?.Category ?? "Development";
            Grid.SetRow(categoryLabel, 4);
            Grid.SetRow(_categoryBox, 5);

            // URL
            var urlLabel = new TextBlock { Text = "API URL (Optional)", Foreground = System.Windows.Media.Brushes.White, Margin = new Thickness(0, 0, 0, 5) };
            _urlBox = new TextBox { Text = existingKey?.Url ?? "", Margin = new Thickness(0, 0, 0, 15) };

            // Description
            var descLabel = new TextBlock { Text = "Description (Optional)", Foreground = System.Windows.Media.Brushes.White, Margin = new Thickness(0, 0, 0, 5) };
            _descriptionBox = new TextBox 
            { 
                Text = existingKey?.Description ?? "",
                TextWrapping = TextWrapping.Wrap,
                AcceptsReturn = true,
                Height = 60,
                Margin = new Thickness(0, 0, 0, 15)
            };

            // Buttons
            var buttonPanel = new StackPanel { Orientation = Orientation.Horizontal, HorizontalAlignment = HorizontalAlignment.Right };
            var cancelButton = new Button 
            { 
                Content = "Cancel", 
                Padding = new Thickness(15, 8, 15, 8), 
                Margin = new Thickness(0, 0, 10, 0),
                Background = System.Windows.Media.Brushes.Gray
            };
            var saveButton = new Button 
            { 
                Content = existingKey == null ? "Add Key" : "Save Changes", 
                Padding = new Thickness(15, 8, 15, 8),
                Background = new System.Windows.Media.SolidColorBrush(System.Windows.Media.Color.FromRgb(0x23, 0x8B, 0xDF))
            };

            cancelButton.Click += (s, e) => { DialogResult = false; Close(); };
            saveButton.Click += SaveButton_Click;

            buttonPanel.Children.Add(cancelButton);
            buttonPanel.Children.Add(saveButton);

            // Add a simple stack panel for URL and Description
            var extraFields = new StackPanel();
            extraFields.Children.Add(urlLabel);
            extraFields.Children.Add(_urlBox);
            extraFields.Children.Add(descLabel);
            extraFields.Children.Add(_descriptionBox);
            Grid.SetRow(extraFields, 6);
            Grid.SetRow(buttonPanel, 7);

            mainGrid.Children.Add(nameLabel);
            mainGrid.Children.Add(_nameBox);
            mainGrid.Children.Add(keyLabel);
            mainGrid.Children.Add(_keyBox);
            mainGrid.Children.Add(categoryLabel);
            mainGrid.Children.Add(_categoryBox);
            mainGrid.Children.Add(extraFields);
            mainGrid.Children.Add(buttonPanel);

            Content = mainGrid;
        }

        private void SaveButton_Click(object sender, RoutedEventArgs e)
        {
            if (string.IsNullOrWhiteSpace(_nameBox.Text) || string.IsNullOrWhiteSpace(_keyBox.Text))
            {
                MessageBox.Show("Name and API Key are required fields.", "Validation Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                return;
            }

            KeyName = _nameBox.Text.Trim();
            ApiKey = _keyBox.Text.Trim();
            Category = _categoryBox.SelectedItem?.ToString() ?? "Development";
            Description = _descriptionBox.Text.Trim();
            ApiUrl = _urlBox.Text.Trim();

            DialogResult = true;
            Close();
        }

        public void PreFillFromProvider(ProviderData provider)
        {
            _nameBox.Text = provider.Name;
            _urlBox.Text = provider.Website;
            _descriptionBox.Text = provider.Description;
            
            // Set category based on provider
            string category = provider.Category switch
            {
                "LLM" => "LLM",
                "Financial Data" => "Financial Data",
                "Trading" => "Trading",
                "Crypto" => "Crypto", 
                "News" => "News",
                "Cloud Services" => "Cloud Services",
                _ => "Development"
            };
            
            // Update category combobox if needed
            if (!_categoryBox.Items.Contains(category))
            {
                _categoryBox.Items.Add(category);
            }
            _categoryBox.SelectedItem = category;
        }
    }
}