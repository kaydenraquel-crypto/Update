using System;
using System.IO;
using System.Linq;

namespace NovaSignalDesktop.Services;

public static class EnvFileLoader
{
    public static int LoadFromDotEnv()
    {
        try
        {
            string? envPath = FindDotEnv();
            if (string.IsNullOrWhiteSpace(envPath) || !File.Exists(envPath))
                return 0;

            int count = 0;
            foreach (var line in File.ReadAllLines(envPath))
            {
                if (string.IsNullOrWhiteSpace(line)) continue;
                var trimmed = line.Trim();
                if (trimmed.StartsWith("#")) continue;
                int idx = trimmed.IndexOf('=');
                if (idx <= 0) continue;
                string key = trimmed.Substring(0, idx).Trim();
                string value = trimmed.Substring(idx + 1).Trim();
                if (key.Length == 0) continue;
                Environment.SetEnvironmentVariable(key, value, EnvironmentVariableTarget.Process);
                count++;
            }
            return count;
        }
        catch
        {
            return 0;
        }
    }

    private static string? FindDotEnv()
    {
        try
        {
            // Start from bin directory and go up several levels to find .env in repo root
            string dir = AppDomain.CurrentDomain.BaseDirectory;
            for (int i = 0; i < 8; i++)
            {
                string candidate = Path.Combine(dir, ".env");
                if (File.Exists(candidate)) return candidate;
                var parent = Directory.GetParent(dir);
                if (parent == null) break;
                dir = parent.FullName;
            }
            // Also check current working directory
            string cwd = Directory.GetCurrentDirectory();
            string cwdEnv = Path.Combine(cwd, ".env");
            if (File.Exists(cwdEnv)) return cwdEnv;
        }
        catch { }
        return null;
    }
}
