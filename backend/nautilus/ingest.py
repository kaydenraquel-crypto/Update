"""
Data ingestion utilities for Nautilus backtesting.

Downloads historical OHLCV bars via yfinance and stores them as Parquet under
data/catalog/{SYMBOL}/bars_{timeframe}.parquet

This keeps a simple, local data catalog that can be consumed by Nautilus or
fallback backtesting code.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional
import logging

import pandas as pd

logger = logging.getLogger(__name__)


def _map_timeframe_to_interval(timeframe: str) -> str:
    tf = (timeframe or '1d').lower()
    if tf in ('1m', '5m', '15m', '30m', '60m', '1h'):
        return {'1m': '1m', '5m': '5m', '15m': '15m', '30m': '30m', '60m': '60m', '1h': '60m'}[tf]
    return '1d'


def fetch_to_parquet(symbol: str,
                     timeframe: str = '1d',
                     start: Optional[str] = None,
                     end: Optional[str] = None,
                     base_dir: str = 'data/catalog') -> str:
    """Fetch OHLCV via yfinance and store as Parquet. Returns filepath.

    Args:
        symbol: e.g., 'AAPL'
        timeframe: '1d' (default) or intraday like '1h'
        start/end: ISO dates like '2020-01-01'
        base_dir: root directory for catalog
    """
    try:
        import yfinance as yf
    except Exception as e:
        raise RuntimeError(f"yfinance required for ingestion: {e}")

    interval = _map_timeframe_to_interval(timeframe)

    # Build output path
    out_dir = Path(base_dir) / symbol.upper()
    out_dir.mkdir(parents=True, exist_ok=True)
    out_file = out_dir / f"bars_{timeframe.lower()}.parquet"

    # Download
    try:
        ticker = yf.Ticker(symbol)
        if start or end:
            hist = ticker.history(start=start, end=end, interval=interval)
        else:
            # Default period
            period = '5y' if interval == '1d' else '730d'  # ~2 years for intraday
            hist = ticker.history(period=period, interval=interval)
        if hist is None or hist.empty:
            raise RuntimeError(f"No data from yfinance for {symbol} {timeframe}")

        df = hist.reset_index().rename(columns={
            'Date': 'time', 'Datetime': 'time',
            'Open': 'open', 'High': 'high', 'Low': 'low', 'Close': 'close', 'Volume': 'volume'
        })
        # Ensure time is timezone-naive UTC
        if 'time' not in df.columns:
            # yfinance may use index
            df['time'] = hist.index
        df['time'] = pd.to_datetime(df['time']).dt.tz_localize(None)

        # Keep required columns
        keep = ['time', 'open', 'high', 'low', 'close', 'volume']
        df = df[keep]
        df.to_parquet(out_file, index=False)
        logger.info(f"Saved {len(df)} bars to {out_file}")
        return str(out_file)
    except Exception as e:
        raise RuntimeError(f"Failed to ingest data for {symbol}: {e}")


def ensure_parquet(symbol: str,
                   timeframe: str = '1d',
                   start: Optional[str] = None,
                   end: Optional[str] = None,
                   base_dir: str = 'data/catalog') -> str:
    """Ensure Parquet exists; fetch if missing. Returns path."""
    path = Path(base_dir) / symbol.upper() / f"bars_{timeframe.lower()}.parquet"
    if path.exists():
        return str(path)
    return fetch_to_parquet(symbol, timeframe=timeframe, start=start, end=end, base_dir=base_dir)

