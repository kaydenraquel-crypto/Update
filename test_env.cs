using System;
using System.IO;

class Program 
{
    static void Main() 
    {
        // Test environment loading like the app does
        string dir = AppDomain.CurrentDomain.BaseDirectory;
        Console.WriteLine($"Base directory: {dir}");
        
        for (int i = 0; i < 8; i++)
        {
            string candidate = Path.Combine(dir, ".env");
            Console.WriteLine($"Looking for .env at: {candidate}");
            if (File.Exists(candidate)) 
            {
                Console.WriteLine($"Found .env at: {candidate}");
                // Load and show contents
                var lines = File.ReadAllLines(candidate);
                foreach(var line in lines.Take(5)) // Show first 5 lines
                {
                    if (!line.StartsWith("#") && !string.IsNullOrWhiteSpace(line))
                        Console.WriteLine($"  {line}");
                }
                break;
            }
            var parent = Directory.GetParent(dir);
            if (parent == null) break;
            dir = parent.FullName;
        }
        
        Console.WriteLine($"SUPERNOVA_URL: {Environment.GetEnvironmentVariable("SUPERNOVA_URL")}");
        Console.WriteLine($"REMOTE_FINGPT_URL: {Environment.GetEnvironmentVariable("REMOTE_FINGPT_URL")}");
        Console.WriteLine($"PREDICTOR_URL: {Environment.GetEnvironmentVariable("PREDICTOR_URL")}");
    }
}