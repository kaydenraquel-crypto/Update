"""
SuperNova analysis tools: technical indicators, risk, portfolio, and backtesting stubs.

All functions degrade gracefully when optional libs are missing.
"""

from __future__ import annotations

import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

import pandas as pd

logger = logging.getLogger(__name__)


def _get_history(symbol: str, period: str = "60d", interval: str = "1d") -> Optional[pd.DataFrame]:
    try:
        import yfinance as yf
        df = yf.Ticker(symbol).history(period=period, interval=interval)
        if df is None or df.empty:
            return None
        return df
    except Exception as e:
        logger.error(f"Failed to fetch history for {symbol}: {e}")
        return None


def compute_indicators(symbol: str,
                       period: str = "180d",
                       interval: str = "1d",
                       indicators: Optional[List[str]] = None) -> Dict[str, Any]:
    """Compute common technical indicators for a symbol.

    indicators: list of indicator keys, e.g., ["sma20","sma50","rsi","macd","bbands"]
    """
    inds = indicators or ["sma20", "sma50", "rsi", "macd", "bbands"]
    df = _get_history(symbol, period=period, interval=interval)
    if df is None:
        return {"symbol": symbol, "error": "no_price_data"}

    close = df["Close"].copy()
    out: Dict[str, Any] = {"symbol": symbol, "period": period, "interval": interval}

    # Try pandas-ta; fallback to manual simple calcs
    try:
        import pandas_ta as ta
        if "sma20" in inds:
            out["sma20"] = float(ta.sma(close, length=20).iloc[-1])
        if "sma50" in inds:
            out["sma50"] = float(ta.sma(close, length=50).iloc[-1])
        if "rsi" in inds:
            out["rsi"] = float(ta.rsi(close, length=14).iloc[-1])
        if "macd" in inds:
            macd = ta.macd(close)
            out["macd"] = {
                "macd": float(macd["MACD_12_26_9"].iloc[-1]),
                "signal": float(macd["MACDs_12_26_9"].iloc[-1]),
                "hist": float(macd["MACDh_12_26_9"].iloc[-1]),
            }
        if "bbands" in inds:
            bb = ta.bbands(close, length=20, std=2)
            out["bbands"] = {
                "lower": float(bb["BBL_20_2.0"].iloc[-1]),
                "mid": float(bb["BBM_20_2.0"].iloc[-1]),
                "upper": float(bb["BBU_20_2.0"].iloc[-1]),
                "width": float((bb["BBU_20_2.0"].iloc[-1] - bb["BBL_20_2.0"].iloc[-1]) / close.iloc[-1]),
            }
    except Exception as e:
        logger.warning(f"pandas_ta unavailable, basic indicators only: {e}")
        # Basic fallbacks
        if "sma20" in inds:
            out["sma20"] = float(close.rolling(20).mean().iloc[-1])
        if "sma50" in inds:
            out["sma50"] = float(close.rolling(50).mean().iloc[-1])
        if "rsi" in inds:
            # Very rough RSI
            delta = close.diff()
            up = delta.clip(lower=0).rolling(14).mean()
            down = -delta.clip(upper=0).rolling(14).mean()
            rs = (up / (down.replace(0, 1e-9))).iloc[-1]
            out["rsi"] = float(100 - (100 / (1 + rs)))

    # Support/resistance from recent highs/lows
    out["current_price"] = float(close.iloc[-1])
    out["support"] = float(close.tail(20).min())
    out["resistance"] = float(close.tail(20).max())
    out["timestamp"] = datetime.utcnow().isoformat()
    return out


def compute_var_es(symbol: str,
                   period: str = "365d",
                   interval: str = "1d",
                   alpha: float = 0.95) -> Dict[str, Any]:
    """Compute historical VaR and ES for a single asset using simple returns."""
    df = _get_history(symbol, period=period, interval=interval)
    if df is None:
        return {"symbol": symbol, "error": "no_price_data"}
    rets = df["Close"].pct_change().dropna()
    if rets.empty:
        return {"symbol": symbol, "error": "no_returns"}
    var = float(-rets.quantile(1 - alpha))
    es = float(-rets[rets <= -var].mean()) if (rets <= -var).any() else var
    return {"symbol": symbol, "alpha": alpha, "VaR": var, "ES": es, "samples": int(len(rets))}


def optimize_portfolio(symbols: List[str],
                       period: str = "365d",
                       interval: str = "1d",
                       method: str = "markowitz",
                       risk_free_rate: float = 0.02) -> Dict[str, Any]:
    """Simple mean-variance optimization using riskfolio-lib if available.
    Returns suggested weights.
    """
    # Fetch prices
    prices = {}
    for s in symbols:
        df = _get_history(s, period=period, interval=interval)
        if df is None or df.empty:
            continue
        prices[s] = df["Close"]
    if len(prices) < 2:
        return {"error": "insufficient_data"}
    P = pd.DataFrame(prices).dropna()
    R = P.pct_change().dropna()

    try:
        import riskfolio as rl
        port = rl.Portfolio(returns=R)
        port.assets_stats(method_mu='hist', method_cov='hist')
        w = port.optimization(model='Classic', rm='MV', obj='Sharpe', rf=risk_free_rate, l=0)
        weights = {sym: float(w.loc[sym, 0]) for sym in w.index}
        return {"weights": weights, "symbols": symbols, "method": method}
    except Exception as e:
        logger.warning(f"riskfolio-lib unavailable or failed: {e}")
        # Fallback: equal weights
        n = len(R.columns)
        weights = {sym: 1.0 / n for sym in R.columns}
        return {"weights": weights, "symbols": list(R.columns), "method": "equal_weight"}


def run_backtest(symbol: str,
                 strategy: str = "buy_hold",
                 start: Optional[str] = None,
                 end: Optional[str] = None) -> Dict[str, Any]:
    """Backtest stub. Tries Nautilus integration; falls back to simple buy&hold.
    """
    try:
        # TODO: integrate actual Nautilus backtest hooks if available
        raise ImportError("Nautilus backtest not wired")
    except Exception:
        # Fallback strategies using yfinance
        df = _get_history(symbol, period="365d", interval="1d")
        if df is None or df.empty:
            return {"error": "no_price_data"}

        close = df["Close"].astype(float)
        rets = close.pct_change().fillna(0.0)

        def kpis(equity_curve):
            import numpy as np
            # Daily
            daily = equity_curve.pct_change().fillna(0.0)
            # Sharpe (assume 252 trading days)
            ann_ret = (equity_curve.iloc[-1] / equity_curve.iloc[0]) ** (252.0 / max(1, len(equity_curve))) - 1.0
            ann_vol = float(daily.std()) * (252.0 ** 0.5)
            sharpe = (ann_ret / ann_vol) if ann_vol > 0 else 0.0
            # Max drawdown
            roll_max = equity_curve.cummax()
            dd = equity_curve / roll_max - 1.0
            max_dd = float(dd.min())
            total_ret = float(equity_curve.iloc[-1] / equity_curve.iloc[0] - 1.0)
            return total_ret, ann_ret, max_dd, sharpe

        if strategy == "sma_crossover":
            try:
                fast = 20
                slow = 50
                try:
                    import pandas_ta as ta
                    fast_sma = ta.sma(close, length=fast)
                    slow_sma = ta.sma(close, length=slow)
                except Exception:
                    fast_sma = close.rolling(fast).mean()
                    slow_sma = close.rolling(slow).mean()
                signal = (fast_sma > slow_sma).astype(float)
                strat_rets = signal.shift(1).fillna(0.0) * rets
                equity = (1.0 + strat_rets).cumprod()
                total_ret, ann_ret, max_dd, sharpe = kpis(equity)
                return {
                    "symbol": symbol,
                    "strategy": "sma_crossover",
                    "return": total_ret,
                    "annual_return": float(ann_ret),
                    "max_drawdown": max_dd,
                    "sharpe": sharpe,
                    "period_days": int(len(close))
                }
            except Exception as e:
                # Fallback to buy & hold
                pass

        # Default: buy & hold
        equity = (1.0 + rets).cumprod()
        total_ret, ann_ret, max_dd, sharpe = kpis(equity)
        return {
            "symbol": symbol,
            "strategy": "buy_hold",
            "return": total_ret,
            "annual_return": float(ann_ret),
            "max_drawdown": max_dd,
            "sharpe": sharpe,
            "period_days": int(len(close))
        }
