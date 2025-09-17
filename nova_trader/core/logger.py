"""
Nova Trader Logging System

Enhanced logging with Nova branding and integration with Nautilus logging.
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional
import colorama
from colorama import Fore, Back, Style
import os

# Initialize colorama for Windows color support
colorama.init()


class NovaFormatter(logging.Formatter):
    """Custom formatter with Nova branding and colors."""
    
    # Color codes for different log levels
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Back.WHITE + Style.BRIGHT,
    }
    
    def __init__(self):
        super().__init__()
        self.start_time = datetime.now()
        
    def format(self, record):
        # Add Nova branding
        nova_prefix = f"{Fore.BLUE}* NOVA{Style.RESET_ALL}"
        
        # Get color for log level
        level_color = self.COLORS.get(record.levelname, '')
        
        # Format timestamp
        timestamp = datetime.fromtimestamp(record.created).strftime('%H:%M:%S.%f')[:-3]
        
        # Format the log message
        message = (
            f"{nova_prefix} "
            f"{Fore.WHITE}{timestamp}{Style.RESET_ALL} "
            f"{level_color}[{record.levelname:8}]{Style.RESET_ALL} "
            f"{Fore.MAGENTA}{record.name}{Style.RESET_ALL} "
            f"-> {record.getMessage()}"
        )
        
        # Add exception info if present
        if record.exc_info:
            message += f"\n{self.formatException(record.exc_info)}"
            
        return message


class NovaLogger:
    """Nova Trader logging system."""
    
    _instance: Optional['NovaLogger'] = None
    _initialized: bool = False
    
    def __new__(cls) -> 'NovaLogger':
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self._setup_logging()
            NovaLogger._initialized = True
    
    def _setup_logging(self) -> None:
        """Set up the Nova Trader logging system."""
        # Create logs directory
        logs_path = Path.home() / ".nova_trader" / "logs"
        logs_path.mkdir(parents=True, exist_ok=True)
        
        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        
        # Clear any existing handlers
        root_logger.handlers.clear()
        
        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        # Optional env override for console level
        env_level = os.getenv("NOVA_TRADER_LOG_LEVEL")
        console_level = getattr(logging, (env_level or "INFO").upper(), logging.INFO)
        console_handler.setLevel(console_level)
        console_handler.setFormatter(NovaFormatter())
        root_logger.addHandler(console_handler)
        
        # File handler for all logs
        log_file = logs_path / f"nova_trader_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # File formatter (no colors)
        file_formatter = logging.Formatter(
            '%(asctime)s [%(levelname)-8s] %(name)s -> %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        root_logger.addHandler(file_handler)
        
        # Create Nova Trader specific logger
        self.logger = logging.getLogger("nova_trader")
        
        # Log startup message
        self.logger.info("* Nova Trader logging system initialized")
        self.logger.info(f"* Log file: {log_file}")
    
    def get_logger(self, name: str = "nova_trader") -> logging.Logger:
        """Get a logger instance."""
        return logging.getLogger(name)
    
    def set_level(self, level: str) -> None:
        """Set the logging level."""
        numeric_level = getattr(logging, level.upper(), logging.INFO)
        logging.getLogger().setLevel(numeric_level)
        
        # Also update console handler
        for handler in logging.getLogger().handlers:
            if isinstance(handler, logging.StreamHandler) and handler.stream == sys.stdout:
                handler.setLevel(numeric_level)
                break
    
    def log_startup_banner(self) -> None:
        """Log the Nova Trader startup banner."""
        logger = self.get_logger()
        
        banner = """
================================================================
  * NOVA TRADER - AI-Powered Algorithmic Trading Platform *
                                                          
  Built on Nautilus Trader Foundation                    
  SuperNova AI Integration                                
  Version 0.1.0 - Development Mode                       
                                                          
  Ready to trade the future!                             
================================================================
        """
        
        for line in banner.strip().split('\n'):
            if line.strip():
                logger.info(line)
    
    def log_system_info(self) -> None:
        """Log system information (degrades gracefully if psutil missing)."""
        import platform
        logger = self.get_logger("system")
        logger.info(f"* Platform: {platform.system()} {platform.release()}")
        logger.info(f"* Python: {platform.python_version()}")
        try:
            import psutil  # type: ignore
            logger.info(f"* Memory: {psutil.virtual_memory().total / (1024**3):.1f} GB")
            logger.info(f"* CPU Cores: {psutil.cpu_count()}")
        except Exception:
            logger.info("* psutil not available; skipping detailed system metrics")
    
    def log_performance_metrics(self, metrics: dict) -> None:
        """Log performance metrics."""
        logger = self.get_logger("performance")
        
        for metric, value in metrics.items():
            if isinstance(value, float):
                logger.info(f"* {metric}: {value:.4f}")
            else:
                logger.info(f"* {metric}: {value}")


# Global logger instance
_nova_logger: Optional[NovaLogger] = None


def get_nova_logger() -> NovaLogger:
    """Get the global Nova Logger instance."""
    global _nova_logger
    if _nova_logger is None:
        _nova_logger = NovaLogger()
    return _nova_logger


def get_logger(name: str = "nova_trader") -> logging.Logger:
    """Get a Nova Trader logger."""
    return get_nova_logger().get_logger(name)
