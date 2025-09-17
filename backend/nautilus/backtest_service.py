"""
Nautilus Backtest Service
-------------------------

Provides a unified `run_backtest` function which prefers a NautilusTrader-based
backtest if the library + configuration are available, and gracefully falls back
to the lightweight local backtester (SMA crossover / buy-hold) otherwise.

This is a scaffold designed to be extended once NautilusTrader runtime and data
catalog are available in your environment. It avoids crashing when Nautilus is
missing and keeps the API stable.
"""

from __future__ import annotations

from typing import Optional, Dict, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


def _nautilus_available() -> bool:
    try:
        import nautilus_trader  # noqa: F401
        return True
    except Exception:
        return False


def run_backtest(symbol: str,
                 strategy: str = "sma_crossover",
                 start: Optional[str] = None,
                 end: Optional[str] = None) -> Dict[str, Any]:
    """Run a backtest. Prefers NautilusTrader if available; else falls back.

    Args:
        symbol: Ticker symbol (e.g., 'AAPL' or 'BTC-USD')
        strategy: Strategy id (currently supports 'sma_crossover' | 'buy_hold')
        start: Optional ISO date
        end: Optional ISO date

    Returns:
        Dict with KPIs: return, annual_return, max_drawdown, sharpe, period_days, strategy
    """
    if _nautilus_available():
        try:
            # Ensure Parquet data is present
            from backend.nautilus.ingest import ensure_parquet
            parquet_path = ensure_parquet(symbol, timeframe='1d', start=start, end=end)

            # Try Nautilus engine runner (scaffold)
            try:
                from backend.nautilus.engine_runner import run_sma_crossover_nautilus
                if strategy == 'sma_crossover':
                    return run_sma_crossover_nautilus(symbol, parquet_path)
            except NotImplementedError as e:
                logger.warning(f"Nautilus engine runner not implemented: {e}")

            # Fallback to local KPI computation to keep outputs consistent
            from backend.ai_agents.tools import run_backtest as _local_run
            return _local_run(symbol, strategy=strategy, start=start, end=end)
        except Exception as e:
            logger.warning(f"Nautilus backtest unavailable, using local fallback: {e}")

    # Fallback to local backtester
    try:
        from backend.ai_agents.tools import run_backtest as _local_run
        return _local_run(symbol, strategy=strategy, start=start, end=end)
    except Exception as e:
        logger.error(f"Local backtest fallback failed: {e}")
        return {"error": f"backtest_failed: {e}"}
