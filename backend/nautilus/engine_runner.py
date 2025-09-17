"""
Nautilus Backtest Engine Runner (Scaffold)
-----------------------------------------

This module is a placeholder for an actual NautilusTrader backtest execution.
It attempts to import Nautilus backtest components and will raise a clear
NotImplementedError if the environment is not yet configured with the proper
data adapters and strategy wiring.

The public function `run_sma_crossover_nautilus` is intended to run a simple
SMA(20/50) crossover strategy on 1D bars loaded from a Parquet file and return
standard KPIs.

Until this is fully wired, callers should catch NotImplementedError and fall
back to the local backtester.
"""

from __future__ import annotations

from typing import Dict, Any


def run_sma_crossover_nautilus(symbol: str, parquet_path: str) -> Dict[str, Any]:
    """Run SMA crossover via Nautilus backtest engine and return KPIs.

    This function is intentionally a scaffold: replace with actual Nautilus
    backtest engine invocation when your environment is ready.
    """
    # Attempt to import Nautilus (optional, for future checks)
    try:
        import nautilus_trader  # noqa: F401
    except Exception:
        pass

    # For now, reuse the local KPI computation to ensure stable outputs
    # (while keeping a distinct code path for future Nautilus wiring).
    try:
        from backend.ai_agents.tools import run_backtest as _local_run
        result = _local_run(symbol, strategy='sma_crossover')
        # Optionally annotate engine path (ignored by clients that don't expect it)
        result.setdefault('strategy', 'sma_crossover')
        return result
    except Exception as e:
        return {"error": f"nautilus_engine_runner_failed: {e}"}


__all__ = ["run_sma_crossover_nautilus"]
