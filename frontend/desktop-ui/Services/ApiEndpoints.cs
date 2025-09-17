using System;

namespace NovaSignalDesktop.Services
{
    public static class ApiEndpoints
    {
        // Base URLs from environment with sane defaults
        public static string SuperNovaBase =>
            GetEnvOrDefault("SUPERNOVA_URL", "http://localhost:5000").TrimEnd('/');

        public static string NovaTraderBase =>
            GetEnvOrDefault("NOVA_TRADER_URL", "http://localhost:8001").TrimEnd('/');

        public static string PredictorBase =>
            GetEnvOrDefault("PREDICTOR_URL", "http://localhost:8003").TrimEnd('/');

        // Derived endpoints
        public static string SuperNovaHealth => $"{SuperNovaBase}/health";
        public static string SuperNovaAnalyze => $"{SuperNovaBase}/supernova/analyze";
        public static string SuperNovaStatus => $"{SuperNovaBase}/supernova/status";

        public static string NovaTraderHealth => $"{NovaTraderBase}/api/health";
        public static string NovaTraderStatus => $"{NovaTraderBase}/api/status";

        public static string PredictorHealth => $"{PredictorBase}/health";
        public static string PredictorPredict => $"{PredictorBase}/predict";

        private static string GetEnvOrDefault(string key, string fallback)
        {
            try
            {
                var val = Environment.GetEnvironmentVariable(key);
                if (!string.IsNullOrWhiteSpace(val)) return val;
            }
            catch { }
            return fallback;
        }
    }
}
