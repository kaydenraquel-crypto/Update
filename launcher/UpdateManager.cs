using System;
using System.IO;
using System.Net.Http;
using System.Threading.Tasks;
using System.IO.Compression;
using Newtonsoft.Json;
using System.Diagnostics;
using System.Windows;
using System.Net;

namespace NovaSignalLauncher
{
    public class UpdateManager
    {
        private readonly HttpClient _httpClient;
        private readonly string _installPath;
        private readonly string _versionFile;
        private static readonly string[] DefaultDriveFolders = {
            @"G:\My Drive\NovaSuite",
            @"G:\My Drive\NovaSignal",
            @"G:\My Drive\NovaSignal-Desktop",
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Google Drive", "NovaSuite"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Google Drive", "NovaSignal"),
            Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), "Google Drive", "NovaSignal-Desktop")
        };

        public UpdateManager(string installPath)
        {
            _httpClient = new HttpClient();
            _installPath = installPath;
            _versionFile = Path.Combine(_installPath, "version.json");
        }

        public async Task<bool> CheckForUpdatesAsync()
        {
            try
            {
                Console.WriteLine("Starting update check...");

                var currentVersion = GetCurrentVersion();
                Console.WriteLine($"Current version: {currentVersion.Version}");

                // Try multiple update sources in order of preference
                var latestVersion = await GetLatestVersionFromMultipleSources();

                if (latestVersion == null)
                {
                    Console.WriteLine("No update sources available. Proceeding without updates.");
                    return false;
                }

                Console.WriteLine($"Latest version found: {latestVersion.Version}");

                // Compare versions - only return true if there's actually a newer version
                var hasNewerVersion = IsNewerVersion(latestVersion.Version, currentVersion.Version);

                if (hasNewerVersion)
                {
                    Console.WriteLine($"Update available: {currentVersion.Version} -> {latestVersion.Version}");
                }
                else
                {
                    Console.WriteLine("You have the latest version. Proceeding with launch.");
                }

                return hasNewerVersion;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Update check failed: {ex.Message}. Proceeding with launch.");
                return false;
            }
        }

        private bool IsGoogleDriveAvailable()
        {
            foreach (var driveFolder in DefaultDriveFolders)
            {
                if (Directory.Exists(driveFolder))
                {
                    var versionFile = Path.Combine(driveFolder, "version.json");
                    var updateFile = Path.Combine(driveFolder, "update.zip");
                    if (File.Exists(versionFile) || File.Exists(updateFile))
                    {
                        return true;
                    }
                }
            }
            return false;
        }

        private async Task<VersionInfo?> GetLatestVersionFromMultipleSources()
        {
            // Try GitHub releases first (most reliable)
            try
            {
                var githubVersion = await GetLatestVersionFromGitHub();
                if (githubVersion != null)
                {
                    Console.WriteLine("Found version info from GitHub releases");
                    return githubVersion;
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"GitHub releases check failed: {ex.Message}");
            }

            // Try Google Drive folders
            try
            {
                var driveVersion = await GetLatestVersionFromGoogleDrive();
                if (driveVersion != null)
                {
                    Console.WriteLine("Found version info from Google Drive");
                    return driveVersion;
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Google Drive check failed: {ex.Message}");
            }

            // Try configured URLs in version.json
            try
            {
                var configuredVersion = await GetLatestVersionAsync();
                if (configuredVersion != null && !IsPlaceholderConfiguration(configuredVersion))
                {
                    Console.WriteLine("Found version info from configured URLs");
                    return configuredVersion;
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Configured URL check failed: {ex.Message}");
            }

            Console.WriteLine("No valid update sources found");
            return null;
        }

        private async Task<VersionInfo?> GetLatestVersionFromGitHub()
        {
            // GitHub releases API for NovaSignal-Desktop
            var githubApiUrl = "https://api.github.com/repos/kaydenraquel-crypto/Update/releases/latest";

            try
            {
                _httpClient.DefaultRequestHeaders.UserAgent.ParseAdd("NovaSignal-Desktop-Launcher/1.0");
                var response = await _httpClient.GetStringAsync(githubApiUrl);
                var release = JsonConvert.DeserializeObject<dynamic>(response);

                if (release?.tag_name != null)
                {
                    var version = release.tag_name.ToString().TrimStart('v');
                    var downloadUrl = "";

                    // Find the main application zip in assets
                    if (release.assets != null)
                    {
                        foreach (var asset in release.assets)
                        {
                            if (asset.name.ToString().Contains("NovaSignal-Desktop") && asset.name.ToString().EndsWith(".zip"))
                            {
                                downloadUrl = asset.browser_download_url;
                                break;
                            }
                        }
                    }

                    return new VersionInfo
                    {
                        Version = version,
                        UpdateUrl = downloadUrl,
                        ReleaseNotes = release.body?.ToString() ?? "",
                        ReleaseDate = release.published_at?.ToString() ?? DateTime.Now.ToString("yyyy-MM-dd")
                    };
                }
            }
            catch (Exception ex)
            {
                Console.WriteLine($"GitHub API request failed: {ex.Message}");
            }

            return null;
        }

        private async Task<VersionInfo?> GetLatestVersionFromGoogleDrive()
        {
            foreach (var driveFolder in DefaultDriveFolders)
            {
                if (Directory.Exists(driveFolder))
                {
                    var versionFile = Path.Combine(driveFolder, "version.json");
                    if (File.Exists(versionFile))
                    {
                        try
                        {
                            var content = await File.ReadAllTextAsync(versionFile);
                            var versionInfo = JsonConvert.DeserializeObject<VersionInfo>(content);

                            if (versionInfo != null)
                            {
                                // Set update URL to local Google Drive file if not specified
                                if (string.IsNullOrWhiteSpace(versionInfo.UpdateUrl))
                                {
                                    var updateFile = Path.Combine(driveFolder, "update.zip");
                                    if (File.Exists(updateFile))
                                    {
                                        versionInfo.UpdateUrl = updateFile;
                                    }
                                }

                                return versionInfo;
                            }
                        }
                        catch (Exception ex)
                        {
                            Console.WriteLine($"Failed to read Google Drive version file: {ex.Message}");
                        }
                    }
                }
            }
            return null;
        }

        private bool IsPlaceholderConfiguration(VersionInfo versionInfo)
        {
            return !string.IsNullOrEmpty(versionInfo.UpdateUrl) && versionInfo.UpdateUrl.Contains("YOUR_GOOGLE_DRIVE_FILE_ID") ||
                   !string.IsNullOrEmpty(versionInfo.VersionCheckUrl) && versionInfo.VersionCheckUrl.Contains("YOUR_VERSION_FILE_ID");
        }

        public async Task<bool> DownloadAndInstallUpdateAsync(IProgress<int>? progress = null)
        {
            try
            {
                var latestVersion = await GetLatestVersionAsync();
                if (latestVersion == null) return false;

                // Determine update package source (local path or URL)
                var (isLocalFile, resolvedPathOrUrl) = ResolveUpdateSource(latestVersion.UpdateUrl);

                progress?.Report(10);

                // Acquire update package
                var updatePath = Path.Combine(Path.GetTempPath(), "novasignal_update.zip");
                if (isLocalFile)
                {
                    if (!File.Exists(resolvedPathOrUrl))
                        throw new FileNotFoundException($"Update package not found: {resolvedPathOrUrl}");

                    File.Copy(resolvedPathOrUrl, updatePath, true);
                    progress?.Report(80);
                }
                else
                {
                    if (string.IsNullOrWhiteSpace(resolvedPathOrUrl))
                        throw new InvalidOperationException("No update source configured. Set updateUrl in version.json or place update.zip in your Google Drive folder.");

                    // Only use HTTP download for actual HTTP/HTTPS URLs
                    if (resolvedPathOrUrl.StartsWith("http://", StringComparison.OrdinalIgnoreCase) ||
                        resolvedPathOrUrl.StartsWith("https://", StringComparison.OrdinalIgnoreCase))
                    {
                        await DownloadFileAsync(resolvedPathOrUrl, updatePath, progress ?? new Progress<int>());
                    }
                    else
                    {
                        // Handle as local file copy
                        if (File.Exists(resolvedPathOrUrl))
                        {
                            File.Copy(resolvedPathOrUrl, updatePath, true);
                            progress?.Report(80);
                        }
                        else
                        {
                            throw new FileNotFoundException($"Update file not found: {resolvedPathOrUrl}");
                        }
                    }
                }

                progress?.Report(80);

                // Extract and install
                await ExtractUpdateAsync(updatePath);

                progress?.Report(100);

                // Update version file
                File.WriteAllText(_versionFile, JsonConvert.SerializeObject(latestVersion, Formatting.Indented));

                return true;
            }
            catch (Exception ex)
            {
                MessageBox.Show($"Update failed: {ex.Message}", "Update Error",
                              MessageBoxButton.OK, MessageBoxImage.Error);
                return false;
            }
        }

        private async Task<VersionInfo?> GetLatestVersionAsync()
        {
            try
            {
                // Read version from local file first (for Google Drive setup)
                if (File.Exists(_versionFile))
                {
                    var versionJson = await File.ReadAllTextAsync(_versionFile);
                    var versionInfo = JsonConvert.DeserializeObject<VersionInfo>(versionJson);

                    if (!string.IsNullOrEmpty(versionInfo?.VersionCheckUrl) &&
                        !versionInfo.VersionCheckUrl.Contains("YOUR_VERSION_FILE_ID"))
                    {
                        // Try to get latest version from configured source (local path or URL)
                        try
                        {
                            var (isLocalFile, pathOrUrl) = ResolveVersionSource(versionInfo.VersionCheckUrl);
                            if (isLocalFile)
                            {
                                if (File.Exists(pathOrUrl))
                                {
                                    var latestJsonLocal = await File.ReadAllTextAsync(pathOrUrl);
                                    return JsonConvert.DeserializeObject<VersionInfo>(latestJsonLocal) ?? versionInfo;
                                }
                                // If a directory was provided, look for version.json inside it
                                if (Directory.Exists(pathOrUrl))
                                {
                                    var candidate = Path.Combine(pathOrUrl, "version.json");
                                    if (File.Exists(candidate))
                                    {
                                        var latestJsonLocal = await File.ReadAllTextAsync(candidate);
                                        return JsonConvert.DeserializeObject<VersionInfo>(latestJsonLocal) ?? versionInfo;
                                    }
                                }
                                // Fall back if not found
                                return versionInfo;
                            }
                            else
                            {
                                // Only use HTTP client for actual HTTP/HTTPS URLs
                                var url = ConvertGoogleDriveUrl(pathOrUrl);
                                if (url.StartsWith("http://", StringComparison.OrdinalIgnoreCase) ||
                                    url.StartsWith("https://", StringComparison.OrdinalIgnoreCase))
                                {
                                    var latestJson = await _httpClient.GetStringAsync(url);
                                    return JsonConvert.DeserializeObject<VersionInfo>(latestJson) ?? versionInfo;
                                }
                                else
                                {
                                    // Handle as local file path
                                    if (File.Exists(url))
                                    {
                                        var latestJsonLocal = await File.ReadAllTextAsync(url);
                                        return JsonConvert.DeserializeObject<VersionInfo>(latestJsonLocal) ?? versionInfo;
                                    }
                                    return versionInfo;
                                }
                            }
                        }
                        catch
                        {
                            // Fall back to local version
                            return versionInfo;
                        }
                    }

                    // If no usable VersionCheckUrl is configured, try default local Google Drive folders
                    foreach (var driveFolder in DefaultDriveFolders)
                    {
                        if (Directory.Exists(driveFolder))
                        {
                            var candidate = Path.Combine(driveFolder, "version.json");
                            if (File.Exists(candidate))
                            {
                                var latestJsonLocal = await File.ReadAllTextAsync(candidate);
                                return JsonConvert.DeserializeObject<VersionInfo>(latestJsonLocal) ?? versionInfo;
                            }
                        }
                    }

                    return versionInfo;
                }

                // No local version file, attempt default Google Drive folders if present
                foreach (var driveFolder in DefaultDriveFolders)
                {
                    if (Directory.Exists(driveFolder))
                    {
                        var candidate = Path.Combine(driveFolder, "version.json");
                        if (File.Exists(candidate))
                        {
                            var latestJsonLocal = await File.ReadAllTextAsync(candidate);
                            return JsonConvert.DeserializeObject<VersionInfo>(latestJsonLocal);
                        }
                    }
                }

                return null;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Failed to get latest version: {ex.Message}");
                return null;
            }
        }

        private VersionInfo GetCurrentVersion()
        {
            try
            {
                if (File.Exists(_versionFile))
                {
                    var json = File.ReadAllText(_versionFile);
                    return JsonConvert.DeserializeObject<VersionInfo>(json) ?? new VersionInfo { Version = "0.0.0" };
                }

                return new VersionInfo { Version = "0.0.0" };
            }
            catch
            {
                return new VersionInfo { Version = "0.0.0" };
            }
        }

        private bool IsNewerVersion(string latestVersion, string currentVersion)
        {
            try
            {
                // Normalize version strings (remove 'v' prefix if present)
                var normalizedLatest = latestVersion.TrimStart('v').Trim();
                var normalizedCurrent = currentVersion.TrimStart('v').Trim();

                // Try to parse as semantic versions
                if (Version.TryParse(normalizedLatest, out var latest) &&
                    Version.TryParse(normalizedCurrent, out var current))
                {
                    return latest > current;
                }

                // Fallback to string comparison if version parsing fails
                Console.WriteLine($"Version parsing failed, using string comparison: '{normalizedLatest}' vs '{normalizedCurrent}'");
                return string.Compare(normalizedLatest, normalizedCurrent, StringComparison.OrdinalIgnoreCase) > 0;
            }
            catch (Exception ex)
            {
                Console.WriteLine($"Version comparison failed: {ex.Message}. Assuming no update needed.");
                return false;
            }
        }

        private string ConvertGoogleDriveUrl(string shareUrl)
        {
            // Convert Google Drive sharing URL to direct download
            // From: https://drive.google.com/file/d/FILE_ID/view?usp=sharing
            // To: https://drive.google.com/uc?export=download&id=FILE_ID

            if (string.IsNullOrWhiteSpace(shareUrl))
                return shareUrl;

            if (shareUrl.Contains("drive.google.com/file/d/"))
            {
                try
                {
                    var parts = shareUrl.Split(new[] { "/d/", "/view" }, StringSplitOptions.None);
                    if (parts.Length >= 2 && !string.IsNullOrWhiteSpace(parts[1]))
                    {
                        var fileId = parts[1];
                        return $"https://drive.google.com/uc?export=download&id={fileId}";
                    }
                }
                catch
                {
                    // Fall back to original URL if parsing fails
                }
            }

            return shareUrl; // Already in direct download format or local path
        }

        private (bool isLocalFile, string pathOrUrl) ResolveUpdateSource(string updateUrlOrPath)
        {
            if (string.IsNullOrWhiteSpace(updateUrlOrPath))
            {
                // Default to local Google Drive folder update.zip if present
                foreach (var driveFolder in DefaultDriveFolders)
                {
                    var localZip = Path.Combine(driveFolder, "update.zip");
                    if (File.Exists(localZip)) return (true, localZip);
                }
                return (false, "");
            }

            // If looks like a file path
            if (updateUrlOrPath.StartsWith("\\\\") || updateUrlOrPath.Contains(":\\"))
            {
                // If directory, assume update.zip inside
                if (Directory.Exists(updateUrlOrPath))
                {
                    var candidate = Path.Combine(updateUrlOrPath, "update.zip");
                    return (true, candidate);
                }
                return (true, updateUrlOrPath);
            }

            // Treat as URL (handle Google Drive share conversion)
            return (false, ConvertGoogleDriveUrl(updateUrlOrPath));
        }

        private (bool isLocalFile, string pathOrUrl) ResolveVersionSource(string versionUrlOrPath)
        {
            if (string.IsNullOrWhiteSpace(versionUrlOrPath))
            {
                foreach (var driveFolder in DefaultDriveFolders)
                {
                    var candidate = Path.Combine(driveFolder, "version.json");
                    if (File.Exists(candidate)) return (true, candidate);
                }
                return (false, "");
            }

            // Handle file:// URLs
            if (versionUrlOrPath.StartsWith("file:", StringComparison.OrdinalIgnoreCase))
            {
                try
                {
                    var uri = new Uri(versionUrlOrPath);
                    if (uri.IsFile) return (true, uri.LocalPath);
                }
                catch
                {
                    // If URI parsing fails, try to extract path manually
                    var path = versionUrlOrPath.Substring(5); // Remove "file:"
                    if (path.StartsWith("///")) path = path.Substring(3); // Remove "///"
                    else if (path.StartsWith("//")) path = path.Substring(2); // Remove "//"
                    return (true, path);
                }
            }

            // Handle local file paths
            if (versionUrlOrPath.StartsWith("\\\\") || versionUrlOrPath.Contains(":\\") ||
                versionUrlOrPath.StartsWith("/") || Path.IsPathRooted(versionUrlOrPath))
            {
                return (true, versionUrlOrPath);
            }

            // Handle HTTP/HTTPS URLs
            if (versionUrlOrPath.StartsWith("http://", StringComparison.OrdinalIgnoreCase) ||
                versionUrlOrPath.StartsWith("https://", StringComparison.OrdinalIgnoreCase))
            {
                return (false, versionUrlOrPath);
            }

            // Default to treating as local file path
            return (true, versionUrlOrPath);
        }

        private async Task DownloadFileAsync(string url, string filePath, IProgress<int> progress)
        {
            using var response = await _httpClient.GetAsync(url, HttpCompletionOption.ResponseHeadersRead);
            response.EnsureSuccessStatusCode();

            var totalBytes = response.Content.Headers.ContentLength ?? -1L;
            var totalBytesRead = 0L;

            using var contentStream = await response.Content.ReadAsStreamAsync();
            using var fileStream = new FileStream(filePath, FileMode.Create, FileAccess.Write, FileShare.None);

            var buffer = new byte[8192];
            var isMoreToRead = true;

            while (isMoreToRead)
            {
                var read = await contentStream.ReadAsync(buffer, 0, buffer.Length);
                if (read == 0)
                {
                    isMoreToRead = false;
                }
                else
                {
                    await fileStream.WriteAsync(buffer, 0, read);
                    totalBytesRead += read;

                    if (totalBytes > 0)
                    {
                        var progressPercentage = (int)((totalBytesRead * 70) / totalBytes) + 10; // 10-80% for download
                        progress?.Report(progressPercentage);
                    }
                }
            }
        }

        private async Task ExtractUpdateAsync(string zipPath)
        {
            await Task.Run(() =>
            {
                // Create backup of current installation (not used for rollback here, but reserved)
                var backupPath = Path.Combine(Path.GetTempPath(), "novasignal_backup");
                if (Directory.Exists(backupPath))
                    Directory.Delete(backupPath, true);
                Directory.CreateDirectory(backupPath);

                var currentExe = Process.GetCurrentProcess().MainModule?.FileName ?? string.Empty;
                using var archive = ZipFile.OpenRead(zipPath);
                foreach (var entry in archive.Entries)
                {
                    if (string.IsNullOrEmpty(entry.FullName)) continue;

                    var destinationPath = Path.GetFullPath(Path.Combine(_installPath, entry.FullName));

                    // Prevent zip-slip
                    if (!destinationPath.StartsWith(Path.GetFullPath(_installPath), StringComparison.OrdinalIgnoreCase))
                        continue;

                    // Skip directories
                    if (entry.FullName.EndsWith("/") || entry.FullName.EndsWith("\\"))
                    {
                        Directory.CreateDirectory(destinationPath);
                        continue;
                    }

                    Directory.CreateDirectory(Path.GetDirectoryName(destinationPath) ?? _installPath);

                    // Skip overwriting the running launcher executable
                    if (!string.IsNullOrEmpty(currentExe) &&
                        destinationPath.Equals(currentExe, StringComparison.OrdinalIgnoreCase))
                    {
                        continue;
                    }

                    entry.ExtractToFile(destinationPath, true);
                }

                // Clean up
                File.Delete(zipPath);
            });
        }

        public void Dispose()
        {
            _httpClient?.Dispose();
        }
    }

    public class VersionInfo
    {
        public string Version { get; set; } = "1.0.0";
        public string Build { get; set; } = "";
        public string UpdateUrl { get; set; } = "";
        public string VersionCheckUrl { get; set; } = "";
        public string ReleaseNotes { get; set; } = "";
        public string MinimumVersion { get; set; } = "";
        public string UpdateSize { get; set; } = "";
        public string ReleaseDate { get; set; } = "";
        public string[] Features { get; set; } = Array.Empty<string>();
    }
}
