"""
Open data ingestors for SEC EDGAR and FRED (free/OSS-friendly)

These classes are optional and degrade gracefully if dependencies are missing.

Usage:
  sec = SECIngestor()
  docs = await sec.fetch_latest_filings("AAPL", forms=["10-K","10-Q"], limit=1)

  fred = FREDIngestor()
  series = await fred.fetch_series(["CPIAUCSL","UNRATE"], start="2015-01-01")
"""

from __future__ import annotations

import os
import io
import logging
import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime

import pandas as pd

logger = logging.getLogger(__name__)


class SECIngestor:
    def __init__(self):
        # Try to import preferred libraries
        self._mode = None
        self._client = None

        # Option 1: edgartools
        try:
            import edgar
            self._mode = "edgartools"
            self._client = edgar
            # Set user agent identity if provided
            identity = os.getenv("SEC_IDENTITY")
            if identity:
                try:
                    edgar.set_identity(identity)
                except Exception:
                    pass
            logger.info("SECIngestor using edgartools")
            return
        except Exception:
            pass

        # Option 2: sec-edgar-downloader
        try:
            from sec_edgar_downloader import Downloader
            self._mode = "sec-edgar-downloader"
            self._client = Downloader(".")
            logger.info("SECIngestor using sec-edgar-downloader")
            return
        except Exception:
            pass

        logger.warning("SECIngestor: no SEC library available; falling back to yfinance summaries only")

    async def fetch_latest_filings(self, symbol: str, forms: List[str], limit: int = 1) -> List[Dict[str, Any]]:
        """Fetch latest filings' text content and metadata."""
        try:
            if self._mode == "edgartools":
                # Using edgartools to fetch filings
                import edgar
                results: List[Dict[str, Any]] = []
                company = edgar.Company(symbol, symbol)
                for form in forms:
                    filings = company.get_filings(form)
                    count = 0
                    for f in filings:
                        try:
                            text = f.obj().text() if hasattr(f, 'obj') else str(f)
                            results.append({
                                "symbol": symbol,
                                "form": form,
                                "text": text,
                                "metadata": {
                                    "cik": getattr(f, 'cik', None),
                                    "filed_at": getattr(f, 'filed', None),
                                    "accession": getattr(f, 'accession_number', None),
                                }
                            })
                            count += 1
                            if count >= limit:
                                break
                        except Exception:
                            continue
                return results

            if self._mode == "sec-edgar-downloader":
                results: List[Dict[str, Any]] = []
                for form in forms:
                    try:
                        filings = await asyncio.to_thread(self._client.get, form, symbol, amount=limit)
                        # sec-edgar-downloader writes to disk; here we only return metadata
                        results.append({
                            "symbol": symbol,
                            "form": form,
                            "text": "",
                            "metadata": {"downloaded": True}
                        })
                    except Exception:
                        continue
                return results

            # Fallback: try yfinance long business summary
            try:
                import yfinance as yf
                info = yf.Ticker(symbol).info
                txt = info.get('longBusinessSummary', '')
                if not txt:
                    return []
                return [{
                    "symbol": symbol,
                    "form": "SUMMARY",
                    "text": txt,
                    "metadata": {"source": "yfinance"}
                }]
            except Exception:
                return []

        except Exception as e:
            logger.error(f"SECIngestor error for {symbol}: {e}")
            return []


class FREDIngestor:
    def __init__(self):
        self._fred = None
        try:
            from fredapi import Fred
            api_key = os.getenv("FRED_API_KEY")
            self._fred = Fred(api_key=api_key)
            logger.info("FREDIngestor initialized")
        except Exception:
            logger.warning("FREDIngestor unavailable (install fredapi and set FRED_API_KEY)")

    async def fetch_series(self, series_ids: List[str], start: Optional[str] = None, end: Optional[str] = None) -> Dict[str, pd.DataFrame]:
        """Fetch one or more FRED series as DataFrames."""
        out: Dict[str, pd.DataFrame] = {}
        if self._fred is None:
            return out

        try:
            for sid in series_ids:
                data = await asyncio.to_thread(self._fred.get_series, sid)
                if data is None:
                    continue
                df = pd.DataFrame({sid: data})
                if start:
                    df = df[df.index >= start]
                if end:
                    df = df[df.index <= end]
                out[sid] = df
            return out
        except Exception as e:
            logger.error(f"FRED fetch failed: {e}")
            return out

