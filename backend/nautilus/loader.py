"""
Loader utilities for Nautilus backtesting.

Provides a simple function to load Parquet OHLCV data produced by
backend.nautilus.ingest into a pandas DataFrame.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional
import pandas as pd


def load_parquet_bars(symbol: str,
                      timeframe: str = '1d',
                      base_dir: str = 'data/catalog') -> pd.DataFrame:
    path = Path(base_dir) / symbol.upper() / f"bars_{timeframe.lower()}.parquet"
    if not path.exists():
        raise FileNotFoundError(f"Parquet bars not found: {path}")
    df = pd.read_parquet(path)
    return df


__all__ = ["load_parquet_bars"]

