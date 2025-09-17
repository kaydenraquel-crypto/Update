using System;
using System.Diagnostics;
using System.IO;
using System.Threading.Tasks;
using System.Windows;
using Microsoft.Win32;
using System.Net.Http;

namespace NovaSignalLauncher
{
    public partial class LauncherWindow : Window
    {
        private UpdateManager _updateManager;
        private readonly string _installPath;
        private bool _updateInProgress = false;

        public LauncherWindow()
        {
            InitializeComponent();
            _installPath = AppContext.BaseDirectory;
            _updateManager = new UpdateManager(_installPath);

            Loaded += LauncherWindow_Loaded;
        }

        private async void LauncherWindow_Loaded(object sender, RoutedEventArgs e)
        {
            try
            {
                await CheckForUpdatesAsync();
            }
            catch (Exception ex)
            {
                // Silently handle update check failures - don't prevent launcher from working
                Console.WriteLine($"Update check failed: {ex.Message}");
                StatusText.Text = "Ready to launch";
            }
            LoadSettings();
        }

        private async Task CheckForUpdatesAsync()
        {
            try
            {
                StatusText.Text = "Checking for updates...";
                var hasUpdate = await _updateManager.CheckForUpdatesAsync();

                if (hasUpdate)
                {
                    UpdatePanel.Visibility = Visibility.Visible;
                    UpdateText.Text = "A new version of NovaSignal Desktop is available. Update now to get the latest features and improvements.";
                    StatusText.Text = "Update available";
                }
                else
                {
                    StatusText.Text = "Ready to launch";
                    UpdatePanel.Visibility = Visibility.Collapsed;
                }
            }
            catch (Exception ex)
            {
                StatusText.Text = "Ready to launch";
                UpdatePanel.Visibility = Visibility.Collapsed;
                Console.WriteLine($"Update check failed: {ex.Message}");
            }
        }

        private async void UpdateButton_Click(object sender, RoutedEventArgs e)
        {
            if (_updateInProgress) return;

            try
            {
                _updateInProgress = true;
                UpdateButton.IsEnabled = false;
                UpdateProgress.Visibility = Visibility.Visible;

                var progress = new Progress<int>(percent =>
                {
                    Dispatcher.Invoke(() =>
                    {
                        UpdateProgress.Value = percent;
                        StatusText.Text = $"Updating... {percent}%";
                    });
                });

                var success = await _updateManager.DownloadAndInstallUpdateAsync(progress);

                if (success)
                {
                    MessageBox.Show("Update completed successfully! The application will restart.", "Update Complete",
                                  MessageBoxButton.OK, MessageBoxImage.Information);

                    // Restart the application
                    Process.Start(Process.GetCurrentProcess().MainModule?.FileName ?? "NovaSignalLauncher.exe");
                    Application.Current.Shutdown();
                }
                else
                {
                    MessageBox.Show("Update failed. Please try again later.", "Update Error",
                                  MessageBoxButton.OK, MessageBoxImage.Error);
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Update error: {ex.Message}", "Update Error",
                              MessageBoxButton.OK, MessageBoxImage.Error);
            }
            finally
            {
                _updateInProgress = false;
                UpdateButton.IsEnabled = true;
                UpdateProgress.Visibility = Visibility.Collapsed;
                StatusText.Text = "Ready to launch";
            }
        }

        private void LaunchDesktopButton_Click(object sender, RoutedEventArgs e)
        {
            try
            {
                SaveSettings("desktop");
                LaunchApplication("desktop");
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Failed to launch desktop application: {ex.Message}", "Launch Error",
                              MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private void LaunchWebButton_Click(object sender, RoutedEventArgs e)
        {
            try
            {
                SaveSettings("web");
                LaunchApplication("web");
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Failed to launch web application: {ex.Message}", "Launch Error",
                              MessageBoxButton.OK, MessageBoxImage.Error);
            }
        }

        private async void LaunchApplication(string type)
        {
            StatusText.Text = $"Launching {type} application...";

            if (type == "desktop")
            {
                // Get the root project directory (go up from launcher location)
                var rootPath = Path.GetFullPath(Path.Combine(_installPath, "..", "..", "..", "..", ".."));

                // Launch desktop application (support packaged and dev layouts)
                var desktopPath = Path.Combine(rootPath, "frontend", "desktop-ui", "NovaSignalDesktop.exe");
                if (!File.Exists(desktopPath))
                {
                    desktopPath = Path.Combine(rootPath, "frontend", "desktop-ui", "bin", "Release", "net8.0-windows", "NovaSignalDesktop.exe");
                }
                if (!File.Exists(desktopPath))
                {
                    desktopPath = Path.Combine(rootPath, "frontend", "desktop-ui", "bin", "Debug", "net8.0-windows", "NovaSignalDesktop.exe");
                }
                if (!File.Exists(desktopPath))
                {
                    // Try recursive search under desktop-ui
                    var baseDir = Path.Combine(rootPath, "frontend", "desktop-ui");
                    if (Directory.Exists(baseDir))
                    {
                        var candidates = Directory.GetFiles(baseDir, "NovaSignalDesktop*.exe", SearchOption.AllDirectories);
                        if (candidates.Length > 0) desktopPath = candidates[0];
                    }
                }

                if (File.Exists(desktopPath))
                {
                    Process.Start(new ProcessStartInfo
                    {
                        FileName = desktopPath,
                        WorkingDirectory = Path.GetDirectoryName(desktopPath),
                        UseShellExecute = true
                    });
                }
                else
                {
                    // Try dotnet run as fallback only if project exists
                    var projectPath = Path.Combine(rootPath, "frontend", "desktop-ui");
                    var hasProject = Directory.Exists(projectPath) && Directory.GetFiles(projectPath, "*.csproj", SearchOption.TopDirectoryOnly).Length > 0;
                    if (hasProject)
                    {
                        Process.Start(new ProcessStartInfo
                        {
                            FileName = "dotnet",
                            Arguments = "run",
                            WorkingDirectory = projectPath,
                            UseShellExecute = true
                        });
                    }
                    else
                    {
                        MessageBox.Show($"Desktop executable not found. Searched paths:\n{desktopPath}\nProject path: {projectPath}", "Launch Error", MessageBoxButton.OK, MessageBoxImage.Warning);
                    }
                }
            }
            else if (type == "web")
            {
                var targetUrl = "http://localhost:3003";

                // Check if webapp is already running on port 3003
                if (await IsUrlAvailableAsync(targetUrl))
                {
                    // Webapp is already running, just open it
                    Process.Start(new ProcessStartInfo
                    {
                        FileName = targetUrl,
                        UseShellExecute = true
                    });
                }
                else
                {
                    MessageBox.Show("NovaSignal webapp is not running at http://localhost:3003\n\nPlease start the webapp first, then use this launcher.",
                                  "Webapp Not Running", MessageBoxButton.OK, MessageBoxImage.Information);
                }
            }

            if (RememberChoiceCheckBox.IsChecked == true)
            {
                // Auto-launch next time
                Environment.Exit(0);
            }
        }

        private void StartBackendServices(string? rootPath = null)
        {
            try
            {
                // Use root path if provided, otherwise fall back to install path
                var basePath = rootPath ?? _installPath;

                // Prefer bundled Python runtime if present
                var bundledPython = Path.Combine(basePath, "runtime", "python", "python.exe");
                var pythonExe = File.Exists(bundledPython) ? bundledPython : "python";

                // Start Nova Trader backend if it exists
                var novaTraderPath = Path.Combine(basePath, "nova_trader");
                if (Directory.Exists(novaTraderPath))
                {
                    Process.Start(new ProcessStartInfo
                    {
                        FileName = pythonExe,
                        Arguments = "-m nova_trader.main --host localhost --port 8000",
                        WorkingDirectory = basePath,
                        UseShellExecute = true,
                        WindowStyle = ProcessWindowStyle.Hidden
                    });
                }

                // Start SuperNova AI Bridge if it exists
                var supernovaBridge = Path.Combine(basePath, "backend", "supernova_ai_bridge.py");
                if (File.Exists(supernovaBridge))
                {
                    Process.Start(new ProcessStartInfo
                    {
                        FileName = pythonExe,
                        Arguments = "backend/supernova_ai_bridge.py",
                        WorkingDirectory = basePath,
                        UseShellExecute = true,
                        WindowStyle = ProcessWindowStyle.Hidden
                    });
                }

                // Start enhanced AI service if it exists
                var enhancedAI = Path.Combine(basePath, "enhanced_ai_service.py");
                if (File.Exists(enhancedAI))
                {
                    Process.Start(new ProcessStartInfo
                    {
                        FileName = pythonExe,
                        Arguments = "enhanced_ai_service.py",
                        WorkingDirectory = basePath,
                        UseShellExecute = true,
                        WindowStyle = ProcessWindowStyle.Hidden
                    });
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Failed to start backend services: {ex.Message}", "Service Error",
                              MessageBoxButton.OK, MessageBoxImage.Warning);
            }
        }

        private string ResolvePython()
        {
            var bundledPython = Path.Combine(_installPath, "runtime", "python", "python.exe");
            return File.Exists(bundledPython) ? bundledPython : "python";
        }

        private async Task<bool> IsUrlAvailableAsync(string url, int timeoutMs = 800)
        {
            try
            {
                using var client = new HttpClient { Timeout = TimeSpan.FromMilliseconds(timeoutMs) };
                using var response = await client.GetAsync(url);
                return response.IsSuccessStatusCode;
            }
            catch
            {
                return false;
            }
        }

        private void SettingsButton_Click(object sender, RoutedEventArgs e)
        {
            var settingsWindow = new SettingsWindow(_installPath);
            settingsWindow.ShowDialog();
        }

        private void ExitButton_Click(object sender, RoutedEventArgs e)
        {
            Application.Current.Shutdown();
        }

        private void LoadSettings()
        {
            try
            {
                using var key = Registry.CurrentUser.OpenSubKey(@"SOFTWARE\NovaSignal\Launcher");
                if (key != null)
                {
                    var rememberChoice = key.GetValue("RememberChoice")?.ToString() == "True";
                    var lastChoice = key.GetValue("LastChoice")?.ToString();

                    RememberChoiceCheckBox.IsChecked = rememberChoice;

                    if (rememberChoice && !string.IsNullOrEmpty(lastChoice))
                    {
                        // Auto-launch based on saved preference
                        LaunchApplication(lastChoice);
                    }
                }
            }
            catch
            {
                // Settings not found or error reading registry
            }
        }

        private void SaveSettings(string choice)
        {
            try
            {
                using var key = Registry.CurrentUser.CreateSubKey(@"SOFTWARE\NovaSignal\Launcher");
                key?.SetValue("RememberChoice", RememberChoiceCheckBox.IsChecked == true);
                key?.SetValue("LastChoice", choice);
            }
            catch
            {
                // Error saving settings
            }
        }

        protected override void OnClosed(EventArgs e)
        {
            _updateManager?.Dispose();
            base.OnClosed(e);
        }
    }
}
