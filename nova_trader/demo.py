#!/usr/bin/env python3
"""
Nova Trader Demo Script

A simple demonstration of Nova Trader capabilities.
This shows the basic startup, configuration, and components.
"""

import asyncio
import sys
from pathlib import Path

# Add nova_trader to path for imports
sys.path.append(str(Path(__file__).parent))

from core import NovaEngine, NovaConfig, get_nova_logger


async def main():
    """Main demo function."""
    # Set UTF-8 encoding for Windows console
    import os
    os.system('chcp 65001')
    
    print("* Starting Nova Trader Demo...")
    
    try:
        # Initialize Nova Trader
        config = NovaConfig(
            environment="development",
            paper_trading=True,
            supernova_enabled=False,  # Disable for demo
            novavault_enabled=False,  # Disable for demo
        )
        
        # Create engine
        engine = NovaEngine(config)
        
        # Initialize and start
        if await engine.initialize():
            if await engine.start():
                print("\n* Nova Trader started successfully!")
                
                # Show status
                status = engine.get_status()
                print("\n* Current Status:")
                for component, state in status["components"].items():
                    status_mark = "[OK]" if state in ["initialized", "running"] else "[ERROR]"
                    print(f"   {status_mark} {component.title().replace('_', ' ')}: {state}")
                
                # Run for a few seconds
                print("\n* Running for 5 seconds...")
                await asyncio.sleep(5)
                
                # Health check
                health = engine.get_health_check()
                health_status = "HEALTHY" if health['overall'] else "UNHEALTHY"
                print(f"\n* Health Check: {health_status}")
                
                # Stop engine
                await engine.stop()
                print("\n* Demo completed successfully!")
            else:
                print("* Failed to start Nova Trader")
        else:
            print("* Failed to initialize Nova Trader")
            
    except KeyboardInterrupt:
        print("\n* Demo interrupted by user")
    except Exception as e:
        print(f"* Demo failed with error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Run the demo
    asyncio.run(main())