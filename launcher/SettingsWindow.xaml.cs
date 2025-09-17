using System;
using System.IO;
using System.Windows;
using Microsoft.Win32;

namespace NovaSignalLauncher
{
    public partial class SettingsWindow : Window
    {
        private readonly string _installPath;

        public SettingsWindow(string installPath)
        {
            InitializeComponent();
            _installPath = installPath;
            LoadSettings();
        }

        private void LoadSettings()
        {
            try
            {
                InstallPathTextBox.Text = _installPath;

                using var key = Registry.CurrentUser.OpenSubKey(@"SOFTWARE\NovaSignal\Launcher");
                if (key != null)
                {
                    AutoUpdateCheckBox.IsChecked = key.GetValue("AutoUpdate")?.ToString() == "True";
                    AutoDownloadCheckBox.IsChecked = key.GetValue("AutoDownload")?.ToString() == "True";
                    StartMinimizedCheckBox.IsChecked = key.GetValue("StartMinimized")?.ToString() == "True";
                    CloseAfterLaunchCheckBox.IsChecked = key.GetValue("CloseAfterLaunch")?.ToString() == "True";
                    GoogleDriveIdTextBox.Text = key.GetValue("GoogleDriveId")?.ToString() ?? "";

                    var defaultMode = key.GetValue("DefaultMode")?.ToString() ?? "Ask";
                    DefaultModeComboBox.SelectedIndex = defaultMode switch
                    {
                        "Desktop" => 1,
                        "Web" => 2,
                        _ => 0
                    };

                    var updateSource = key.GetValue("UpdateSource")?.ToString() ?? "GoogleDrive";
                    UpdateSourceComboBox.SelectedIndex = updateSource switch
                    {
                        "GitHub" => 1,
                        "Custom" => 2,
                        _ => 0
                    };
                }
                else
                {
                    // Set defaults
                    AutoUpdateCheckBox.IsChecked = true;
                    AutoDownloadCheckBox.IsChecked = false;
                    CloseAfterLaunchCheckBox.IsChecked = true;
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Failed to load settings: {ex.Message}", "Settings Error",
                              MessageBoxButton.OK, MessageBoxImage.Warning);
            }
        }

        private void SaveSettings()
        {
            try
            {
                using var key = Registry.CurrentUser.CreateSubKey(@"SOFTWARE\NovaSignal\Launcher");
                if (key != null)
                {
                    key.SetValue("AutoUpdate", AutoUpdateCheckBox.IsChecked == true);
                    key.SetValue("AutoDownload", AutoDownloadCheckBox.IsChecked == true);
                    key.SetValue("StartMinimized", StartMinimizedCheckBox.IsChecked == true);
                    key.SetValue("CloseAfterLaunch", CloseAfterLaunchCheckBox.IsChecked == true);
                    key.SetValue("GoogleDriveId", GoogleDriveIdTextBox.Text);

                    var defaultMode = DefaultModeComboBox.SelectedIndex switch
                    {
                        1 => "Desktop",
                        2 => "Web",
                        _ => "Ask"
                    };
                    key.SetValue("DefaultMode", defaultMode);

                    var updateSource = UpdateSourceComboBox.SelectedIndex switch
                    {
                        1 => "GitHub",
                        2 => "Custom",
                        _ => "GoogleDrive"
                    };
                    key.SetValue("UpdateSource", updateSource);
                }
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Failed to save settings: {ex.Message}", "Settings Error",
                              MessageBoxButton.OK, MessageBoxImage.Warning);
            }
        }

        private void BrowseInstallPath_Click(object sender, RoutedEventArgs e)
        {
            MessageBox.Show("Install path cannot be changed after installation.", "Information",
                          MessageBoxButton.OK, MessageBoxImage.Information);
        }

        private void ResetDefaults_Click(object sender, RoutedEventArgs e)
        {
            var result = MessageBox.Show("Reset all settings to default values?", "Reset Settings",
                                       MessageBoxButton.YesNo, MessageBoxImage.Question);

            if (result == MessageBoxResult.Yes)
            {
                AutoUpdateCheckBox.IsChecked = true;
                AutoDownloadCheckBox.IsChecked = false;
                StartMinimizedCheckBox.IsChecked = false;
                CloseAfterLaunchCheckBox.IsChecked = true;
                DefaultModeComboBox.SelectedIndex = 0;
                UpdateSourceComboBox.SelectedIndex = 0;
                GoogleDriveIdTextBox.Text = "";
            }
        }

        private void OK_Click(object sender, RoutedEventArgs e)
        {
            SaveSettings();
            DialogResult = true;
            Close();
        }

        private void Cancel_Click(object sender, RoutedEventArgs e)
        {
            DialogResult = false;
            Close();
        }
    }
}