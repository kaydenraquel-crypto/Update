using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Text;

namespace NovaSignalDesktop.Services;

public static class ProcessLauncher
{
public static Process? StartWithVaultEnv(string fileName, string arguments, VaultStorage vault, IEnumerable<(string ProviderId, string KeyName)> keys, string? workingDirectory = null, IDictionary<string, string>? extraEnv = null)
    {
        try
        {
            var psi = new ProcessStartInfo
            {
                FileName = fileName,
                Arguments = arguments,
                UseShellExecute = false,
            };
            if (!string.IsNullOrWhiteSpace(workingDirectory))
                psi.WorkingDirectory = workingDirectory!;

            foreach (var (provider, key) in keys)
            {
                if (vault.TryGet(provider, key, out var value) && !string.IsNullOrWhiteSpace(value))
                {
                    psi.Environment[key] = value!;
                }
            }
            if (extraEnv != null)
            {
                foreach (var kv in extraEnv)
                {
                    if (!string.IsNullOrEmpty(kv.Key) && kv.Value != null)
                        psi.Environment[kv.Key] = kv.Value;
                }
            }
            return Process.Start(psi);
        }
        catch
        {
            return null;
        }
    }

public static Process? StartWithVaultEnvAndCapture(string fileName, string arguments, VaultStorage vault, IEnumerable<(string ProviderId, string KeyName)> keys, Action<string>? onStdout = null, Action<string>? onStderr = null, string? workingDirectory = null, IDictionary<string, string>? extraEnv = null)
    {
        try
        {
            var psi = new ProcessStartInfo
            {
                FileName = fileName,
                Arguments = arguments,
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                StandardOutputEncoding = Encoding.UTF8,
                StandardErrorEncoding = Encoding.UTF8,
                CreateNoWindow = true,
            };
            if (!string.IsNullOrWhiteSpace(workingDirectory))
                psi.WorkingDirectory = workingDirectory!;

            foreach (var (provider, key) in keys)
            {
                if (vault.TryGet(provider, key, out var value) && !string.IsNullOrWhiteSpace(value))
                {
                    psi.Environment[key] = value!;
                }
            }
            if (extraEnv != null)
            {
                foreach (var kv in extraEnv)
                {
                    if (!string.IsNullOrEmpty(kv.Key) && kv.Value != null)
                        psi.Environment[kv.Key] = kv.Value;
                }
            }

            var proc = new Process { StartInfo = psi, EnableRaisingEvents = true };
            if (onStdout != null)
                proc.OutputDataReceived += (_, e) => { if (e.Data != null) onStdout(e.Data + "\n"); };
            if (onStderr != null)
                proc.ErrorDataReceived += (_, e) => { if (e.Data != null) onStderr(e.Data + "\n"); };

            if (!proc.Start()) return null;
            proc.BeginOutputReadLine();
            proc.BeginErrorReadLine();
            return proc;
        }
        catch
        {
            return null;
        }
    }
}

