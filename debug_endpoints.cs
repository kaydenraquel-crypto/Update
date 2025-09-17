using System;
using System.IO;

class Program 
{
    static void Main() 
    {
        // Simulate the app's environment loading
        try 
        {
            // Load .env file like the app does
            string dir = AppDomain.CurrentDomain.BaseDirectory;
            for (int i = 0; i < 8; i++)
            {
                string candidate = Path.Combine(dir, ".env");
                if (File.Exists(candidate)) 
                {
                    Console.WriteLine($"Found .env at: {candidate}");
                    foreach (var line in File.ReadAllLines(candidate))
                    {
                        if (string.IsNullOrWhiteSpace(line) || line.Trim().StartsWith("#")) continue;
                        int idx = line.IndexOf('=');
                        if (idx <= 0) continue;
                        string key = line.Substring(0, idx).Trim();
                        string value = line.Substring(idx + 1).Trim();
                        if (key.Length > 0)
                            Environment.SetEnvironmentVariable(key, value, EnvironmentVariableTarget.Process);
                    }
                    break;
                }
                var parent = Directory.GetParent(dir);
                if (parent == null) break;
                dir = parent.FullName;
            }
        } catch (Exception e) {
            Console.WriteLine($"Error loading .env: {e.Message}");
        }
        
        // Test the same endpoint resolution as ApiEndpoints.cs
        string GetEnvOrDefault(string key, string fallback)
        {
            try
            {
                var val = Environment.GetEnvironmentVariable(key);
                if (!string.IsNullOrWhiteSpace(val)) return val;
            }
            catch { }
            return fallback;
        }
        
        var superNovaBase = GetEnvOrDefault("SUPERNOVA_URL", "http://localhost:5000").TrimEnd('/');
        var novaTraderBase = GetEnvOrDefault("NOVA_TRADER_URL", "http://localhost:8001").TrimEnd('/');
        var predictorBase = GetEnvOrDefault("PREDICTOR_URL", "http://localhost:8003").TrimEnd('/');
        
        Console.WriteLine($"SuperNova Base: {superNovaBase}");
        Console.WriteLine($"Nova Trader Base: {novaTraderBase}");
        Console.WriteLine($"Predictor Base: {predictorBase}");
        
        Console.WriteLine($"SuperNova Health: {superNovaBase}/health");
        Console.WriteLine($"Nova Trader Health: {novaTraderBase}/api/health");
        Console.WriteLine($"Predictor Health: {predictorBase}/health");
    }
}