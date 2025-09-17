"""
Simple SuperNova API Server
Avoids problematic dependencies while providing core functionality
"""

import os
import sys
from typing import Optional
import asyncio
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta, timedelta
from typing import Dict, Any, Optional

# Import our simple enhanced AI
from simple_enhanced_ai import simple_enhanced_ai, initialize_sample_data
# Import the advanced enhanced AI service (LangGraph + RAG + tools)
try:
    from enhanced_ai_service import enhanced_ai_service
    ENHANCED_AVAILABLE = True
except Exception as _e:
    enhanced_ai_service = None
    ENHANCED_AVAILABLE = False

# Attempt to import backtest tools
try:
    sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
    from backend.ai_agents.tools import run_backtest as _run_backtest
    BACKTEST_AVAILABLE = True
except Exception:
    BACKTEST_AVAILABLE = False

# Attempt to import Nautilus backtest service
try:
    from backend.nautilus.backtest_service import run_backtest as _nautilus_run_backtest
    NAUTILUS_BACKTEST_AVAILABLE = True
except Exception:
    NAUTILUS_BACKTEST_AVAILABLE = False
import time
import requests

# Request models
class EnhancedAnalysisRequest(BaseModel):
    query: str
    symbol: str
    analysis_type: str = "comprehensive"
    portfolio_value: float = 10000.0
    timeframe: str = "1d"

class DocumentUploadRequest(BaseModel):
    document_text: str
    document_type: str = "financial_document"
    metadata: Dict[str, Any] = {}

class BacktestRequest(BaseModel):
    symbol: str
    strategy: Optional[str] = 'sma_crossover'
    start: Optional[str] = None
    end: Optional[str] = None

# Initialize FastAPI app
app = FastAPI(
    title="SuperNova AI Simple API",
    description="Bloomberg Terminal Killer - Simplified Version",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Initialize the system on startup"""
    print("Initializing SuperNova AI Simple API...")
    initialize_sample_data()
    print("SuperNova AI Simple API ready!")

@app.get("/")
async def root():
    return {
        "message": "SuperNova AI Simple API",
        "version": "1.0.0",
        "status": "online",
        "description": "Bloomberg Terminal Killer - Simplified Version",
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "api": "healthy",
        "enhanced_ai": "available",
        "claude_ai": "available" if simple_enhanced_ai.claude else "limited",
        "document_store": f"{len(simple_enhanced_ai.documents)} documents",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/ai/analyze/enhanced")
async def enhanced_ai_analysis(request: EnhancedAnalysisRequest):
    """Enhanced AI analysis endpoint"""
    try:
        # Prefer advanced enhanced AI if available
        if ENHANCED_AVAILABLE and enhanced_ai_service is not None:
            result = await enhanced_ai_service.enhanced_ai_analysis(
                query=request.query,
                symbol=request.symbol,
                analysis_type=request.analysis_type,
                portfolio_value=request.portfolio_value,
                timeframe=request.timeframe,
            )
            return result
        else:
            # Fallback to simple implementation
            result = await simple_enhanced_ai.enhanced_analysis(
                query=request.query,
                symbol=request.symbol,
                portfolio_value=request.portfolio_value
            )
            return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ai/analyze/basic")
async def basic_ai_analysis(query: str, symbol: str, timeframe: str = "1d"):
    """Basic AI analysis (simplified)"""
    try:
        market_data = simple_enhanced_ai.get_market_data(symbol)
        technical_analysis = simple_enhanced_ai.generate_technical_analysis(market_data)

        return {
            "analysis": f"Basic analysis for {symbol}: {technical_analysis}",
            "symbol": symbol,
            "timeframe": timeframe,
            "market_data": market_data,
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/rag/upload_document")
async def upload_document(request: DocumentUploadRequest):
    """Upload document to knowledge base"""
    try:
        simple_enhanced_ai.add_document(
            request.document_text,
            {
                "document_type": request.document_type,
                "upload_timestamp": datetime.now().isoformat(),
                **request.metadata
            }
        )

        return {
            "status": "success",
            "message": "Document uploaded to knowledge base",
            "total_documents": len(simple_enhanced_ai.documents),
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/market/data/{symbol}")
async def get_market_data(symbol: str):
    """Get market data for a symbol"""
    try:
        data = simple_enhanced_ai.get_market_data(symbol)
        return data

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/market/overview")
async def market_overview():
    """Get market overview"""
    try:
        symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "SPY", "QQQ"]
        overview_data = {}

        for symbol in symbols:
            overview_data[symbol] = simple_enhanced_ai.get_market_data(symbol)

        return {
            "market_data": overview_data,
            "last_updated": datetime.now().isoformat(),
            "data_source": "simple_mock_data"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ai/analyze/supernova")
async def supernova_ai_analysis(request: EnhancedAnalysisRequest):
    """Advanced SuperNova analysis with tools and RAG (explicit endpoint)."""
    if not ENHANCED_AVAILABLE or enhanced_ai_service is None:
        raise HTTPException(status_code=503, detail="Enhanced AI service not available on this instance")
    try:
        result = await enhanced_ai_service.enhanced_ai_analysis(
            query=request.query,
            symbol=request.symbol,
            analysis_type=request.analysis_type,
            portfolio_value=request.portfolio_value,
            timeframe=request.timeframe,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/backtest/run")
async def backtest_run(req: BacktestRequest):
    """Run a backtest. Tries Nautilus backend if available; otherwise falls back to local SMA/buy-hold."""
    try:
        if NAUTILUS_BACKTEST_AVAILABLE:
            return _nautilus_run_backtest(req.symbol, strategy=req.strategy or 'sma_crossover', start=req.start, end=req.end)
        if BACKTEST_AVAILABLE:
            return _run_backtest(req.symbol, strategy=req.strategy or 'sma_crossover', start=req.start, end=req.end)
        raise HTTPException(status_code=503, detail="No backtest implementation available")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Simple candle cache (memory)
_CANDLE_CACHE: Dict[str, Dict[str, Any]] = {}
_CACHE_TTL_SEC = 60


@app.get("/market/candles")
async def market_candles(symbol: str, timeframe: str = "1h", limit: int = 300, provider: str = "auto", nocache: int = 0):
    """Return OHLCV candles for a symbol.

    - timeframe supported: 1m, 5m, 15m, 1h, 4h, 1d
    - If ALPHA_VANTAGE_KEY is present, fetch real data; otherwise fallback to generated candles
    """
    try:
        av_key = os.getenv("ALPHA_VANTAGE_KEY", "")
        polygon_key = os.getenv("POLYGON_API_KEY", "")
        candles = []

        # Cache lookup
        cache_key = f"{symbol}:{timeframe}:{limit}"
        cached = _CANDLE_CACHE.get(cache_key)
        if cached and not nocache and (time.time() - cached.get("ts", 0) < _CACHE_TTL_SEC):
            return {
                "symbol": symbol,
                "timeframe": timeframe,
                "source": cached.get("source", "cache"),
                "candles": cached.get("data", [])[-limit:],
            }

        # Provider 1: Polygon (if configured)
        if polygon_key:
            try:
                tf = timeframe.lower()
                if tf in ("1m", "5m", "15m"):
                    multiplier = int(tf.replace("m", ""))
                    timespan = "minute"
                    days = {"1m": 2, "5m": 5, "15m": 10}[tf]
                elif tf == "1h":
                    multiplier, timespan, days = 1, "hour", 30
                elif tf == "4h":
                    multiplier, timespan, days = 4, "hour", 120
                else:
                    multiplier, timespan, days = 1, "day", 365

                end = datetime.utcnow().date()
                start = end - timedelta(days=days)
                url = f"https://api.polygon.io/v2/aggs/ticker/{symbol}/range/{multiplier}/{timespan}/{start}/{end}"
                params = {"adjusted": "true", "sort": "asc", "limit": 50000, "apiKey": polygon_key}
                r = requests.get(url, params=params, timeout=8)
                r.raise_for_status()
                results = r.json().get("results", [])
                for row in results[-limit:]:
                    t = int(row.get("t", 0) // 1000)
                    candles.append({
                        "time": t,
                        "open": float(row.get("o", 0)),
                        "high": float(row.get("h", 0)),
                        "low": float(row.get("l", 0)),
                        "close": float(row.get("c", 0)),
                        "volume": int(row.get("v", 0)),
                    })
                if candles:
                    _CANDLE_CACHE[cache_key] = {"data": candles, "ts": time.time(), "source": "polygon"}
                    return {"symbol": symbol, "timeframe": timeframe, "source": "polygon", "candles": candles[-limit:]}
            except Exception as e:
                print(f"Polygon fetch failed: {e}")

        # Provider 2: Alpha Vantage
        if av_key and not candles:
            try:
                tf_map = {
                    "1m": "1min",
                    "5m": "5min",
                    "15m": "15min",
                    "1h": "60min",
                    "4h": "60min",
                    "1d": "daily",
                }
                tf = tf_map.get(timeframe.lower(), "60min")

                if tf == "daily":
                    url = "https://www.alphavantage.co/query"
                    params = {
                        "function": "TIME_SERIES_DAILY_ADJUSTED",
                        "symbol": symbol,
                        "outputsize": "compact",
                        "apikey": av_key,
                    }
                    r = requests.get(url, params=params, timeout=8)
                    data = r.json().get("Time Series (Daily)", {})
                    for ts, row in list(data.items())[:limit][::-1]:
                        t = int(time.mktime(time.strptime(ts, "%Y-%m-%d")))
                        candles.append({
                            "time": t,
                            "open": float(row["1. open"]),
                            "high": float(row["2. high"]),
                            "low": float(row["3. low"]),
                            "close": float(row["4. close"]),
                            "volume": int(float(row.get("6. volume", 0)))
                        })
                else:
                    url = "https://www.alphavantage.co/query"
                    params = {
                        "function": "TIME_SERIES_INTRADAY",
                        "symbol": symbol,
                        "interval": tf,
                        "outputsize": "compact",
                        "apikey": av_key,
                    }
                    r = requests.get(url, params=params, timeout=8)
                    key = f"Time Series ({tf})"
                    data = r.json().get(key, {})
                    intr = []
                    for ts, row in list(data.items())[::-1]:
                        t = int(time.mktime(time.strptime(ts, "%Y-%m-%d %H:%M:%S")))
                        intr.append({
                            "time": t,
                            "open": float(row["1. open"]),
                            "high": float(row["2. high"]),
                            "low": float(row["3. low"]),
                            "close": float(row["4. close"]),
                            "volume": int(float(row.get("5. volume", 0)))
                        })
                    if timeframe.lower() == "4h":
                        bucket = []
                        for row in intr:
                            bucket.append(row)
                            if len(bucket) == 4:
                                o = bucket[0]; c = bucket[-1]
                                candles.append({
                                    "time": c["time"],
                                    "open": o["open"],
                                    "high": max(b["high"] for b in bucket),
                                    "low": min(b["low"] for b in bucket),
                                    "close": c["close"],
                                    "volume": sum(int(b.get("volume", 0)) for b in bucket)
                                })
                                bucket = []
                        if bucket:
                            o = bucket[0]; c = bucket[-1]
                            candles.append({
                                "time": c["time"],
                                "open": o["open"],
                                "high": max(b["high"] for b in bucket),
                                "low": min(b["low"] for b in bucket),
                                "close": c["close"],
                                "volume": sum(int(b.get("volume", 0)) for b in bucket)
                            })
                    else:
                        candles = intr[-limit:]
            except Exception as e:
                print(f"Alpha Vantage fetch failed: {e}. Falling back to generator.")
                candles = []

        if not candles:
            sec_map = {"1m":60, "5m":300, "15m":900, "1h":3600, "4h":14400, "1d":86400}
            interval = sec_map.get(timeframe, 3600)
            now = int(time.time())
            price = simple_enhanced_ai.get_market_data(symbol).get("current_price", 100)
            for i in range(limit, 0, -1):
                t = now - i*interval
                change = (0.5 - (i % 10)/10) * (price * 0.01)
                openp = price
                closep = max(1, price + change)
                highp = max(openp, closep) + abs(change) * 0.5
                lowp = min(openp, closep) - abs(change) * 0.5
                vol = int(50000 + (abs(change) * 100000))
                candles.append({"time": t, "open": openp, "high": highp, "low": lowp, "close": closep, "volume": vol})
                price = closep

        source = "alpha_vantage" if (os.getenv("ALPHA_VANTAGE_KEY") and len(candles) > 0) else ("polygon" if polygon_key else "mock")
        _CANDLE_CACHE[cache_key] = {"data": candles, "ts": time.time(), "source": source}
        return {"symbol": symbol, "timeframe": timeframe, "source": source, "candles": candles[-limit:]}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents/search")
async def search_documents(query: str, limit: int = 5):
    """Search documents in knowledge base"""
    try:
        results = simple_enhanced_ai.search_documents(query, limit)

        return {
            "query": query,
            "results": results,
            "total_found": len(results),
            "timestamp": datetime.now().isoformat()
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/system/info")
async def system_info():
    """Get system information"""
    return {
        "version": "1.0.0",
        "features": {
            "enhanced_ai": True,
            "claude_integration": simple_enhanced_ai.claude is not None,
            "document_storage": True,
            "market_data": True,
            "real_time_streaming": False,  # Simplified version
            "vector_search": False  # Using simple keyword search
        },
        "document_count": len(simple_enhanced_ai.documents),
        "dependencies": {
            "langchain": simple_enhanced_ai.claude is not None,
            "chromadb": simple_enhanced_ai.chroma_client is not None
        },
        "timestamp": datetime.now().isoformat()
    }

if __name__ == "__main__":
    print("Starting SuperNova AI Simple API Server...")
    print("=" * 50)

    # Load environment variables
    try:
        from dotenv import load_dotenv
        load_dotenv()
        print("Environment variables loaded from .env")
    except:
        print("No .env file found - using system environment variables")

    claude_key = os.getenv("CLAUDE_API_KEY")
    if claude_key:
        print("SUCCESS: Claude API key found - Enhanced features available")
    else:
        print("WARNING: Claude API key not set - Limited features available")

    # Try multiple ports to find an available one
    import socket

    def find_available_port(start_port=9000):
        """Find an available port starting from start_port"""
        for port in range(start_port, start_port + 100):
            try:
                # Test binding to 0.0.0.0 (same as uvicorn will use)
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    s.bind(('0.0.0.0', port))
                    return port
            except OSError:
                continue
        return None

    def start_server_with_retry():
        """Start server with automatic port retry"""
        for attempt in range(3):  # Try 3 times
            port = find_available_port(9000 + attempt * 10)

            if port is None:
                print(f"Attempt {attempt + 1}: Could not find available port!")
                continue

            try:
                print(f"\nAttempt {attempt + 1}: Starting server on http://localhost:{port}")
                print(f"API Documentation: http://localhost:{port}/docs")
                print(f"Health Check: http://localhost:{port}/health")
                print("=" * 50)

                uvicorn.run(app, host="0.0.0.0", port=port, log_level="info")
                return  # Success - exit function

            except OSError as e:
                if "10048" in str(e):  # Port already in use
                    print(f"Port {port} became unavailable, retrying...")
                    continue
                else:
                    raise e

        print("ERROR: Failed to start server after multiple attempts!")
        input("Press Enter to exit...")
        exit(1)

    start_server_with_retry()



