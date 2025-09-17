using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Threading.Tasks;

namespace NovaSignalDesktop.Services;

public static class PythonBootstrapper
{
    // Ensures a Python venv exists and required packages are installed, then launches the bridge
    // Returns a running Process or null.
    public static async Task<Process?> EnsureAndStartSuperNovaAsync(Action<string>? onLog = null)
    {
        try
        {
            onLog ??= _ => { };

            // Resolve repo root (bin/Debug/... -> repo)
            string baseDir = AppDomain.CurrentDomain.BaseDirectory;
            string repoRoot = Path.GetFullPath(Path.Combine(baseDir, "..", "..", "..", "..", ".."));

            string venvDir = Path.Combine(repoRoot, ".venv");
            string pythonExe = Path.Combine(venvDir, "Scripts", "python.exe");
            string pipExe = Path.Combine(venvDir, "Scripts", "pip.exe");
            string bridgeScript = Path.Combine(repoRoot, "backend", "supernova_bridge.py");

            if (!File.Exists(bridgeScript))
            {
                onLog($"Bridge script not found: {bridgeScript}\n");
                return null;
            }

            // Create venv if missing
            if (!File.Exists(pythonExe))
            {
                onLog("Creating Python virtual environment (.venv)...\n");
                var createVenv = StartProcess("python", "-m venv .venv", workingDirectory: repoRoot, capture: true,
                    onStdout: s => onLog(s), onStderr: s => onLog(s));
                if (createVenv == null)
                {
                    onLog("Failed to start python to create venv. Is Python installed and on PATH?\n");
                    return null;
                }
                await createVenv.WaitForExitAsync();
                if (!File.Exists(pythonExe))
                {
                    onLog("Virtual environment creation failed.\n");
                    return null;
                }
            }

            // Ensure pip is up to date
            onLog("Upgrading pip...\n");
            var upPip = StartProcess(pythonExe, "-m pip install --upgrade pip", capture: true,
                onStdout: s => onLog(s), onStderr: s => onLog(s));
            if (upPip != null) await upPip.WaitForExitAsync();

            // Install required packages for the bridge
            var packages = new[]
            {
                "fastapi", "uvicorn[standard]", "pydantic", "httpx", "aiohttp", "anthropic", "python-dotenv", "finrobot", "autogen"
            };
            onLog($"Installing Python packages: {string.Join(", ", packages)}\n");
            var install = StartProcess(pythonExe, $"-m pip install {string.Join(" ", packages)}", capture: true,
                onStdout: s => onLog(s), onStderr: s => onLog(s));
            if (install != null) await install.WaitForExitAsync();

            // Prepare environment
            var psi = new ProcessStartInfo
            {
                FileName = pythonExe,
                Arguments = $"-X utf8 \"{bridgeScript}\"",
                UseShellExecute = false,
                RedirectStandardOutput = true,
                RedirectStandardError = true,
                StandardOutputEncoding = Encoding.UTF8,
                StandardErrorEncoding = Encoding.UTF8,
                CreateNoWindow = true,
                WorkingDirectory = Path.GetDirectoryName(bridgeScript) ?? repoRoot,
            };

            // Load .env into environment for the child process if present
            string dotEnv = Path.Combine(repoRoot, ".env");
            if (File.Exists(dotEnv))
            {
                foreach (var line in File.ReadAllLines(dotEnv))
                {
                    var trimmed = line.Trim();
                    if (string.IsNullOrWhiteSpace(trimmed) || trimmed.StartsWith("#")) continue;
                    int eq = trimmed.IndexOf('=');
                    if (eq <= 0) continue;
                    string key = trimmed.Substring(0, eq).Trim();
                    string value = trimmed.Substring(eq + 1).Trim();
                    if (key.Length > 0)
                        psi.Environment[key] = value;
                }
            }

            // Sensible defaults (align with launcher scripts)
            if (string.IsNullOrWhiteSpace(psi.Environment["SUPERNOVA_PORT"])) psi.Environment["SUPERNOVA_PORT"] = "5000";
            if (string.IsNullOrWhiteSpace(psi.Environment["SUPERNOVA_URL"])) psi.Environment["SUPERNOVA_URL"] = "http://localhost:5000";
            if (string.IsNullOrWhiteSpace(psi.Environment["REMOTE_FINGPT_URL"]))
                psi.Environment["REMOTE_FINGPT_URL"] = "https://1bs07ywxfo4zuo-8003.proxy.runpod.net";

            var proc = new Process { StartInfo = psi, EnableRaisingEvents = true };
            proc.OutputDataReceived += (_, e) => { if (e.Data != null) onLog(e.Data + "\n"); };
            proc.ErrorDataReceived += (_, e) => { if (e.Data != null) onLog(e.Data + "\n"); };

            onLog("Starting SuperNova Bridge...\n");
            if (!proc.Start())
            {
                onLog("Failed to start SuperNova Bridge process.\n");
                return null;
            }
            proc.BeginOutputReadLine();
            proc.BeginErrorReadLine();
            return proc;
        }
        catch (Exception ex)
        {
            onLog?.Invoke($"Bootstrap error: {ex.Message}\n");
            return null;
        }
    }

    private static Process? StartProcess(string fileName, string arguments, string? workingDirectory = null, bool capture = false, Action<string>? onStdout = null, Action<string>? onStderr = null)
    {
        try
        {
            var psi = new ProcessStartInfo
            {
                FileName = fileName,
                Arguments = arguments,
                UseShellExecute = !capture,
                CreateNoWindow = capture,
                WorkingDirectory = workingDirectory ?? Environment.CurrentDirectory,
            };
            if (capture)
            {
                psi.RedirectStandardOutput = true;
                psi.RedirectStandardError = true;
                psi.StandardOutputEncoding = Encoding.UTF8;
                psi.StandardErrorEncoding = Encoding.UTF8;
            }
            var p = new Process { StartInfo = psi };
            if (capture)
            {
                if (onStdout != null) p.OutputDataReceived += (_, e) => { if (e.Data != null) onStdout(e.Data + "\n"); };
                if (onStderr != null) p.ErrorDataReceived += (_, e) => { if (e.Data != null) onStderr(e.Data + "\n"); };
            }
            if (!p.Start()) return null;
            if (capture)
            {
                p.BeginOutputReadLine();
                p.BeginErrorReadLine();
            }
            return p;
        }
        catch
        {
            return null;
        }
    }
}

