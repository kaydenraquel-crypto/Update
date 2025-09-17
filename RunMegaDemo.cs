using System;
using System.Threading.Tasks;
using NovaSignal.Agents;

class Program
{
    static async Task Main(string[] args)
    {
        Console.WriteLine("🚀 Starting NovaAgent MegaDemo...\n");
        
        var demo = new NovaAgentMegaDemo();
        await demo.StartMegaDemo();
        
        Console.WriteLine("\nDemo completed!");
    }
}
