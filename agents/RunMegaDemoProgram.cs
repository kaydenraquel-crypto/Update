using System;
using System.Threading.Tasks;
using NovaSignal.Agents;

namespace RunMegaDemoApp
{
    class Program
    {
        static async Task Main(string[] args)
        {
            Console.WriteLine("🚀 Starting NovaAgent MegaDemo...\n");
            
            try
            {
                var demo = new NovaAgentMegaDemo();
                await demo.StartMegaDemo();
            }
            catch (Exception ex)
            {
                Console.WriteLine($"❌ Error running MegaDemo: {ex.Message}");
                Console.WriteLine($"📝 Details: {ex}");
            }
            
            Console.WriteLine("\nDemo completed!");
        }
    }
}
