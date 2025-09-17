using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using NovaSignal.TradingView;

namespace NovaSignal.TradingView.Tests
{
    /// <summary>
    /// Simple test class to diagnose candlestick rendering issues
    /// </summary>
    public class ChartTest
    {
        /// <summary>
        /// Generate test OHLC data for debugging
        /// </summary>
        public static List<OHLCData> GenerateTestData()
        {
            var data = new List<OHLCData>();
            var random = new Random();
            var basePrice = 50000.0;
            var baseDate = DateTime.Now.AddDays(-30); // Start 30 days ago

            for (int i = 0; i < 100; i++)
            {
                var dateTime = baseDate.AddMinutes(i * 15); // 15-minute intervals
                
                // Generate realistic OHLC data
                var volatility = 200.0;
                var trend = Math.Sin(i * 0.1) * 500; // Add some trend
                
                var open = basePrice + trend + (random.NextDouble() - 0.5) * volatility;
                var change = (random.NextDouble() - 0.5) * volatility;
                var close = open + change;
                
                var high = Math.Max(open, close) + random.NextDouble() * volatility * 0.3;
                var low = Math.Min(open, close) - random.NextDouble() * volatility * 0.3;
                
                // Ensure OHLC relationships are correct
                high = Math.Max(high, Math.Max(open, close));
                low = Math.Min(low, Math.Min(open, close));
                
                data.Add(new OHLCData(open, high, low, close, dateTime));
            }

            return data;
        }

        /// <summary>
        /// Generate test volume data
        /// </summary>
        public static List<double> GenerateTestVolume(int count)
        {
            var volume = new List<double>();
            var random = new Random();

            for (int i = 0; i < count; i++)
            {
                // Generate realistic volume (always positive)
                volume.Add(random.NextDouble() * 1000000 + 100000);
            }

            return volume;
        }

        /// <summary>
        /// Test the chart with sample data
        /// </summary>
        public static async Task TestChart(TradingViewChart chart)
        {
            try
            {
                Console.WriteLine("🧪 Starting chart test...");

                // Wait for chart to be ready
                if (!chart.IsInitialized)
                {
                    Console.WriteLine("⏳ Waiting for chart initialization...");
                    
                    var timeout = DateTime.Now.AddSeconds(15);
                    while (!chart.IsInitialized && DateTime.Now < timeout)
                    {
                        await Task.Delay(500);
                    }
                    
                    if (!chart.IsInitialized)
                    {
                        Console.WriteLine("❌ Chart initialization timed out");
                        return;
                    }
                }

                Console.WriteLine("✅ Chart is initialized");

                // Generate test data
                var testData = GenerateTestData();
                var testVolume = GenerateTestVolume(testData.Count);

                Console.WriteLine($"📊 Generated {testData.Count} test candles");
                Console.WriteLine($"📈 First candle: {testData[0].DateTime:yyyy-MM-dd HH:mm} O:{testData[0].Open:F2} H:{testData[0].High:F2} L:{testData[0].Low:F2} C:{testData[0].Close:F2}");
                Console.WriteLine($"📈 Last candle: {testData[testData.Count-1].DateTime:yyyy-MM-dd HH:mm} O:{testData[testData.Count-1].Open:F2} H:{testData[testData.Count-1].High:F2} L:{testData[testData.Count-1].Low:F2} C:{testData[testData.Count-1].Close:F2}");

                // Update chart with test data
                await chart.UpdateDataAsync(testData, testVolume);
                
                Console.WriteLine("✅ Test data sent to chart");

                // Set theme
                await chart.SetThemeAsync(true);
                Console.WriteLine("✅ Dark theme applied");

                // Set symbol
                await chart.SetSymbolAsync("BTC-USD");
                Console.WriteLine("✅ Symbol set to BTC-USD");

                Console.WriteLine("🎉 Chart test completed successfully!");
                Console.WriteLine("👀 Check if candlesticks are now visible in the chart");

            }
            catch (Exception ex)
            {
                Console.WriteLine($"❌ Chart test failed: {ex.Message}");
                Console.WriteLine($"🔍 Stack trace: {ex.StackTrace}");
            }
        }

        /// <summary>
        /// Validate OHLC data integrity
        /// </summary>
        public static void ValidateOHLCData(List<OHLCData> data)
        {
            Console.WriteLine($"🔍 Validating {data.Count} OHLC data points...");

            int validCount = 0;
            int invalidCount = 0;

            foreach (var candle in data)
            {
                bool isValid = true;
                var issues = new List<string>();

                // Check for NaN or Infinity
                if (double.IsNaN(candle.Open) || double.IsInfinity(candle.Open))
                {
                    issues.Add("Invalid Open");
                    isValid = false;
                }
                if (double.IsNaN(candle.High) || double.IsInfinity(candle.High))
                {
                    issues.Add("Invalid High");
                    isValid = false;
                }
                if (double.IsNaN(candle.Low) || double.IsInfinity(candle.Low))
                {
                    issues.Add("Invalid Low");
                    isValid = false;
                }
                if (double.IsNaN(candle.Close) || double.IsInfinity(candle.Close))
                {
                    issues.Add("Invalid Close");
                    isValid = false;
                }

                // Check OHLC relationships
                if (candle.High < candle.Low)
                {
                    issues.Add("High < Low");
                    isValid = false;
                }
                if (candle.High < candle.Open)
                {
                    issues.Add("High < Open");
                    isValid = false;
                }
                if (candle.High < candle.Close)
                {
                    issues.Add("High < Close");
                    isValid = false;
                }
                if (candle.Low > candle.Open)
                {
                    issues.Add("Low > Open");
                    isValid = false;
                }
                if (candle.Low > candle.Close)
                {
                    issues.Add("Low > Close");
                    isValid = false;
                }

                if (isValid)
                {
                    validCount++;
                }
                else
                {
                    invalidCount++;
                    Console.WriteLine($"⚠️ Invalid candle at {candle.DateTime}: {string.Join(", ", issues)}");
                    Console.WriteLine($"   O:{candle.Open} H:{candle.High} L:{candle.Low} C:{candle.Close}");
                }
            }

            Console.WriteLine($"✅ Validation complete: {validCount} valid, {invalidCount} invalid candles");
            
            if (invalidCount > 0)
            {
                Console.WriteLine("❌ Data validation failed - fix these issues before charting");
            }
            else
            {
                Console.WriteLine("🎉 All data is valid for charting");
            }
        }
    }
}
