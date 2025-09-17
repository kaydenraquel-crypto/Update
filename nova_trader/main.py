"""
Nova Trader Main Entry Point

Launch Nova Trader with web interface.
"""

import asyncio
import sys
import argparse
from pathlib import Path

# Configure UTF-8 encoding for Windows console
try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from nova_trader.core.logger import get_nova_logger
from nova_trader.core.engine import get_nova_engine
from nova_trader.core.config import get_config
from nova_trader.ui.server import get_nova_web_server


async def main():
    """Main Nova Trader application."""
    parser = argparse.ArgumentParser(description="Nova Trader - AI-Powered Algorithmic Trading Platform")
    parser.add_argument("--host", default="127.0.0.1", help="Web server host")
    parser.add_argument("--port", type=int, default=8000, help="Web server port")
    parser.add_argument("--no-web", action="store_true", help="Run without web interface")
    parser.add_argument("--auto-start", action="store_true", help="Auto-start trading engine")
    
    args = parser.parse_args()
    
    # Initialize logging & config
    nova_logger = get_nova_logger()
    logger = nova_logger.get_logger("nova_main")
    cfg = get_config()
    # Honor configured log level if present
    try:
        nova_logger.set_level(cfg.log_level)
    except Exception:
        pass
    
    # Show startup banner
    nova_logger.log_startup_banner()
    nova_logger.log_system_info()
    
    try:
        if args.no_web:
            # Run in console mode only
            logger.info("* Starting Nova Trader in console mode...")
            nova_engine = get_nova_engine()
            
            if args.auto_start:
                await nova_engine.run_forever()
            else:
                logger.info("* Nova Trader initialized. Use --auto-start to begin trading.")
        else:
            # Start web server mode
            logger.info(f"* Starting Nova Trader Web Interface on {args.host}:{args.port}")
            web_server = get_nova_web_server(args.host, args.port)
            
            if args.auto_start:
                # Auto-initialize and start the engine
                nova_engine = get_nova_engine()
                logger.info("* Auto-starting Nova Trader engine...")
                await nova_engine.initialize()
                await nova_engine.start()
            
            # Start web server (this will run indefinitely)
            await web_server.start_server()
    
    except KeyboardInterrupt:
        logger.info("* Shutdown requested by user")
    except Exception as e:
        logger.error(f"* Fatal error: {e}")
        return 1
    
    logger.info("* Nova Trader shutdown complete")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
