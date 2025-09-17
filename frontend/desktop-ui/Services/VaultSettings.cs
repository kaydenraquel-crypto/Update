using System;
using System.IO;
using System.Security.AccessControl;
using System.Security.Principal;
using System.Text;
using System.Text.Json;

namespace NovaSignalDesktop.Services;

public class VaultSettingsModel
{
    public string PythonPath { get; set; } = "python";
    public string SuperNovaScriptPath { get; set; } = string.Empty;
    public string NautilusRunnerPath { get; set; } = string.Empty;
    public bool AutoInjectOnStartup { get; set; } = false;
    public int LogBufferLimit { get; set; } = 5000;
}

public static class VaultSettings
{
    private static readonly string SettingsDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "NovaSignal", "NovaVault");
    private static readonly string SettingsFile = Path.Combine(SettingsDir, "settings.json");

    public static VaultSettingsModel Load()
    {
        try
        {
            if (!File.Exists(SettingsFile)) return new VaultSettingsModel();
            var json = File.ReadAllText(SettingsFile, Encoding.UTF8);
            return JsonSerializer.Deserialize<VaultSettingsModel>(json) ?? new VaultSettingsModel();
        }
        catch
        {
            return new VaultSettingsModel();
        }
    }

    public static void Save(VaultSettingsModel model)
    {
        Directory.CreateDirectory(SettingsDir);
        var json = JsonSerializer.Serialize(model, new JsonSerializerOptions { WriteIndented = true });
        File.WriteAllText(SettingsFile, json, Encoding.UTF8);

        try
        {
            var fi = new FileInfo(SettingsFile);
            var fs = new FileSecurity();
            var user = WindowsIdentity.GetCurrent().User;
            if (user != null)
            {
                fs.SetOwner(user);
                fs.SetAccessRuleProtection(isProtected: true, preserveInheritance: false);
                fs.AddAccessRule(new FileSystemAccessRule(user, FileSystemRights.FullControl, AccessControlType.Allow));
                fi.SetAccessControl(fs);
            }
            File.SetAttributes(SettingsFile, FileAttributes.Hidden);
        }
        catch { /* best effort */ }
    }
}

