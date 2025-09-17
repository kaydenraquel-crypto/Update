"""
Multi-Source Financial Data Integration
=====================================

Professional-grade data source integrations for the NovaSignal real-time streaming system.
Supports multiple financial data providers with fallback mechanisms and data quality monitoring.

Supported Sources:
- Binance WebSocket API (Crypto)
- Alpha Vantage (Stocks, Forex)
- IEX Cloud (US Equities)
- Polygon.io (Professional Market Data)
- Yahoo Finance (Backup/Free)
- Twelve Data (Global Markets)
"""

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any
from dataclasses import dataclass, asdict
import aiohttp
import websockets
import pandas as pd
import numpy as np
from urllib.parse import urlencode
import yfinance as yf
from concurrent.futures import ThreadPoolExecutor
import ssl
import certifi

# Configure logging
logger = logging.getLogger(__name__)

# Data Models (shared from server.py)
@dataclass
class MarketTick:
    symbol: str
    timestamp: datetime
    price: float
    volume: float
    bid: Optional[float] = None
    ask: Optional[float] = None
    source: str = "unknown"

@dataclass
class OHLCV:
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    timeframe: str = "1m"

@dataclass
class OrderBookLevel:
    price: float
    quantity: float
    count: int = 1

@dataclass
class OrderBook:
    symbol: str
    timestamp: datetime
    bids: List[OrderBookLevel]
    asks: List[OrderBookLevel]
    source: str = "unknown"

# Base Data Source Manager
class DataSourceManager:
    """Enhanced base class for data source managers with advanced features"""

    def __init__(self, source_name: str, priority: int = 50):
        self.source_name = source_name
        self.priority = priority  # Lower = higher priority
        self.is_connected = False
        self.error_count = 0
        self.last_error = None
        self.data_quality_score = 1.0
        self.latency_samples = []
        self.rate_limit_remaining = 1000
        self.last_rate_limit_reset = time.time()
        self.supported_symbols = set()
        self.session = None

    async def initialize(self):
        """Initialize the data source"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=30),
            connector=aiohttp.TCPConnector(
                limit=100,
                limit_per_host=20,
                ssl=ssl.create_default_context(cafile=certifi.where())
            )
        )

    async def cleanup(self):
        """Cleanup resources"""
        if self.session:
            await self.session.close()

    async def connect(self):
        """Connect to data source"""
        raise NotImplementedError

    async def disconnect(self):
        """Disconnect from data source"""
        raise NotImplementedError

    async def subscribe_symbol(self, symbol: str, callback: Callable):
        """Subscribe to symbol updates"""
        raise NotImplementedError

    async def unsubscribe_symbol(self, symbol: str):
        """Unsubscribe from symbol"""
        raise NotImplementedError

    async def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[OHLCV]:
        """Get historical OHLCV data"""
        raise NotImplementedError

    async def get_order_book(self, symbol: str, depth: int = 20) -> Optional[OrderBook]:
        """Get order book data"""
        return None  # Not all sources support this

    def update_latency(self, latency_ms: float):
        """Update latency tracking"""
        self.latency_samples.append(latency_ms)
        if len(self.latency_samples) > 100:
            self.latency_samples.pop(0)

    def calculate_data_quality(self):
        """Calculate data quality score based on various metrics"""
        base_score = 1.0

        # Penalize for errors
        if self.error_count > 0:
            base_score -= min(self.error_count * 0.05, 0.5)

        # Penalize for high latency
        if self.latency_samples:
            avg_latency = np.mean(self.latency_samples)
            if avg_latency > 1000:  # > 1 second
                base_score -= 0.3
            elif avg_latency > 500:  # > 500ms
                base_score -= 0.1

        # Penalize for connection issues
        if not self.is_connected:
            base_score -= 0.5

        self.data_quality_score = max(base_score, 0.0)
        return self.data_quality_score

    def get_health_status(self) -> dict:
        """Get comprehensive health metrics"""
        avg_latency = np.mean(self.latency_samples) if self.latency_samples else 0

        return {
            "source": self.source_name,
            "priority": self.priority,
            "connected": self.is_connected,
            "error_count": self.error_count,
            "last_error": str(self.last_error) if self.last_error else None,
            "data_quality_score": self.calculate_data_quality(),
            "average_latency_ms": avg_latency,
            "rate_limit_remaining": self.rate_limit_remaining,
            "supported_symbols_count": len(self.supported_symbols)
        }

# Binance WebSocket Data Source
class BinanceDataSource(DataSourceManager):
    """Professional Binance WebSocket integration for crypto data"""

    def __init__(self):
        super().__init__("binance", priority=10)  # High priority for crypto
        self.ws_connections = {}
        self.subscriptions = {}
        self.base_url = "wss://stream.binance.com:9443"
        self.api_base = "https://api.binance.com"
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5

    async def connect(self):
        """Connect to Binance WebSocket API"""
        try:
            await self.initialize()

            # Get exchange info to populate supported symbols
            await self._load_exchange_info()

            self.is_connected = True
            self.reconnect_attempts = 0
            logger.info(f"Binance connected with {len(self.supported_symbols)} symbols")

        except Exception as e:
            self.last_error = e
            self.error_count += 1
            self.is_connected = False
            logger.error(f"Binance connection failed: {e}")
            await self._schedule_reconnect()

    async def _load_exchange_info(self):
        """Load supported symbols from Binance exchange info"""
        try:
            url = f"{self.api_base}/api/v3/exchangeInfo"
            async with self.session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    for symbol_info in data.get('symbols', []):
                        if symbol_info.get('status') == 'TRADING':
                            self.supported_symbols.add(symbol_info['symbol'])

        except Exception as e:
            logger.warning(f"Failed to load Binance exchange info: {e}")

    async def subscribe_symbol(self, symbol: str, callback: Callable):
        """Subscribe to Binance real-time streams"""
        symbol = symbol.upper()

        if symbol not in self.supported_symbols and not symbol.endswith('USDT'):
            # Try common USDT pairs
            symbol = f"{symbol}USDT"

        try:
            # Create combined stream for ticker + trade data
            streams = [
                f"{symbol.lower()}@ticker",
                f"{symbol.lower()}@trade",
                f"{symbol.lower()}@depth20@1000ms"
            ]

            stream_url = f"{self.base_url}/stream?streams=" + "/".join(streams)

            # Create WebSocket connection
            ws_task = asyncio.create_task(
                self._handle_websocket_stream(stream_url, symbol, callback)
            )

            self.ws_connections[symbol] = ws_task
            self.subscriptions[symbol] = callback

            logger.info(f"Binance subscribed to {symbol}")

        except Exception as e:
            logger.error(f"Binance subscription failed for {symbol}: {e}")
            self.error_count += 1

    async def _handle_websocket_stream(self, url: str, symbol: str, callback: Callable):
        """Handle Binance WebSocket stream"""
        while self.is_connected:
            try:
                async with websockets.connect(url) as websocket:
                    logger.info(f"Binance WebSocket connected for {symbol}")

                    async for message in websocket:
                        start_time = time.time()

                        try:
                            data = json.loads(message)
                            await self._process_binance_message(data, symbol, callback)

                            # Update latency
                            latency_ms = (time.time() - start_time) * 1000
                            self.update_latency(latency_ms)

                        except Exception as e:
                            logger.error(f"Error processing Binance message: {e}")

            except Exception as e:
                logger.error(f"Binance WebSocket error for {symbol}: {e}")
                self.error_count += 1

                if self.is_connected:
                    await asyncio.sleep(5)  # Wait before reconnect
                else:
                    break

    async def _process_binance_message(self, data: dict, symbol: str, callback: Callable):
        """Process Binance WebSocket message"""
        stream = data.get('stream', '')
        event_data = data.get('data', {})

        if '@ticker' in stream:
            # Process ticker data
            tick = MarketTick(
                symbol=symbol,
                timestamp=datetime.fromtimestamp(event_data.get('E', 0) / 1000),
                price=float(event_data.get('c', 0)),
                volume=float(event_data.get('v', 0)),
                bid=float(event_data.get('b', 0)),
                ask=float(event_data.get('a', 0)),
                source=self.source_name
            )
            await callback(tick)

        elif '@trade' in stream:
            # Process trade data
            tick = MarketTick(
                symbol=symbol,
                timestamp=datetime.fromtimestamp(event_data.get('T', 0) / 1000),
                price=float(event_data.get('p', 0)),
                volume=float(event_data.get('q', 0)),
                source=self.source_name
            )
            await callback(tick)

    async def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[OHLCV]:
        """Get historical klines from Binance"""
        try:
            symbol = symbol.upper()
            if symbol not in self.supported_symbols and not symbol.endswith('USDT'):
                symbol = f"{symbol}USDT"

            # Map timeframe
            interval_map = {
                "1m": "1m", "5m": "5m", "15m": "15m", "1h": "1h", "1d": "1d"
            }
            interval = interval_map.get(timeframe, "15m")

            url = f"{self.api_base}/api/v3/klines"
            params = {
                "symbol": symbol,
                "interval": interval,
                "limit": min(limit, 1000)
            }

            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    data = await response.json()

                    candles = []
                    for kline in data:
                        candles.append(OHLCV(
                            symbol=symbol,
                            timestamp=datetime.fromtimestamp(kline[0] / 1000),
                            open=float(kline[1]),
                            high=float(kline[2]),
                            low=float(kline[3]),
                            close=float(kline[4]),
                            volume=float(kline[5]),
                            timeframe=timeframe
                        ))

                    return candles
                else:
                    raise Exception(f"Binance API error: {response.status}")

        except Exception as e:
            logger.error(f"Binance historical data error: {e}")
            return []

    async def _schedule_reconnect(self):
        """Schedule reconnection attempt"""
        if self.reconnect_attempts < self.max_reconnect_attempts:
            self.reconnect_attempts += 1
            delay = min(2 ** self.reconnect_attempts, 60)  # Exponential backoff

            logger.info(f"Binance reconnecting in {delay}s (attempt {self.reconnect_attempts})")
            await asyncio.sleep(delay)
            await self.connect()

# Alpha Vantage Data Source
class AlphaVantageDataSource(DataSourceManager):
    """Alpha Vantage integration for stocks and forex"""

    def __init__(self, api_key: str):
        super().__init__("alpha_vantage", priority=20)
        self.api_key = api_key
        self.base_url = "https://www.alphavantage.co/query"
        self.polling_tasks = {}
        self.call_limit = 5  # Free tier limit per minute
        self.call_count = 0
        self.last_reset = time.time()

    async def connect(self):
        """Initialize Alpha Vantage connection"""
        await self.initialize()

        # Test API key
        try:
            test_symbol = "AAPL"
            params = {
                "function": "GLOBAL_QUOTE",
                "symbol": test_symbol,
                "apikey": self.api_key
            }

            async with self.session.get(self.base_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()
                    if "Error Message" not in data and "Note" not in data:
                        self.is_connected = True
                        logger.info("Alpha Vantage connected successfully")
                    else:
                        raise Exception("API key invalid or limit exceeded")
                else:
                    raise Exception(f"HTTP {response.status}")

        except Exception as e:
            self.last_error = e
            self.error_count += 1
            logger.error(f"Alpha Vantage connection failed: {e}")

    async def subscribe_symbol(self, symbol: str, callback: Callable):
        """Subscribe to Alpha Vantage polling updates"""
        if not self.is_connected:
            return

        if symbol not in self.polling_tasks:
            task = asyncio.create_task(self._poll_symbol(symbol, callback))
            self.polling_tasks[symbol] = task
            self.subscriptions[symbol] = callback
            logger.info(f"Alpha Vantage polling started for {symbol}")

    async def _poll_symbol(self, symbol: str, callback: Callable):
        """Poll Alpha Vantage for real-time quotes"""
        while self.is_connected and symbol in self.subscriptions:
            try:
                # Check rate limits
                if not await self._check_rate_limit():
                    await asyncio.sleep(60)  # Wait for rate limit reset
                    continue

                start_time = time.time()

                # Get global quote
                params = {
                    "function": "GLOBAL_QUOTE",
                    "symbol": symbol,
                    "apikey": self.api_key
                }

                async with self.session.get(self.base_url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        quote = data.get("Global Quote", {})

                        if quote:
                            tick = MarketTick(
                                symbol=symbol,
                                timestamp=datetime.now(),
                                price=float(quote.get("05. price", 0)),
                                volume=float(quote.get("06. volume", 0)),
                                source=self.source_name
                            )

                            await callback(tick)

                            # Update latency
                            latency_ms = (time.time() - start_time) * 1000
                            self.update_latency(latency_ms)

                # Wait before next poll (respect rate limits)
                await asyncio.sleep(12)  # 5 calls per minute max

            except Exception as e:
                logger.error(f"Alpha Vantage polling error for {symbol}: {e}")
                self.error_count += 1
                await asyncio.sleep(30)

    async def _check_rate_limit(self) -> bool:
        """Check if we can make API calls"""
        current_time = time.time()

        # Reset counter every minute
        if current_time - self.last_reset > 60:
            self.call_count = 0
            self.last_reset = current_time

        return self.call_count < self.call_limit

    async def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[OHLCV]:
        """Get historical data from Alpha Vantage"""
        try:
            if not await self._check_rate_limit():
                return []

            # Map timeframes
            if timeframe in ["1m", "5m", "15m", "30m", "60m"]:
                function = "TIME_SERIES_INTRADAY"
                interval = timeframe
            elif timeframe == "1d":
                function = "TIME_SERIES_DAILY"
                interval = None
            else:
                function = "TIME_SERIES_DAILY"
                interval = None

            params = {
                "function": function,
                "symbol": symbol,
                "apikey": self.api_key,
                "outputsize": "compact"
            }

            if interval:
                params["interval"] = interval

            async with self.session.get(self.base_url, params=params) as response:
                if response.status == 200:
                    data = await response.json()

                    # Find time series data
                    time_series_key = None
                    for key in data.keys():
                        if "Time Series" in key:
                            time_series_key = key
                            break

                    if not time_series_key:
                        return []

                    time_series = data[time_series_key]
                    candles = []

                    for timestamp_str, ohlcv_data in list(time_series.items())[:limit]:
                        candles.append(OHLCV(
                            symbol=symbol,
                            timestamp=datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S" if " " in timestamp_str else "%Y-%m-%d"),
                            open=float(ohlcv_data["1. open"]),
                            high=float(ohlcv_data["2. high"]),
                            low=float(ohlcv_data["3. low"]),
                            close=float(ohlcv_data["4. close"]),
                            volume=float(ohlcv_data["5. volume"]),
                            timeframe=timeframe
                        ))

                    return sorted(candles, key=lambda x: x.timestamp)

        except Exception as e:
            logger.error(f"Alpha Vantage historical data error: {e}")
            return []

# IEX Cloud Data Source
class IEXCloudDataSource(DataSourceManager):
    """IEX Cloud integration for US equities"""

    def __init__(self, api_key: str, sandbox: bool = False):
        super().__init__("iex_cloud", priority=15)
        self.api_key = api_key
        self.base_url = "https://sandbox-api.iexapis.com/stable" if sandbox else "https://cloud.iexapis.com/stable"
        self.polling_tasks = {}

    async def connect(self):
        """Initialize IEX Cloud connection"""
        await self.initialize()

        try:
            # Test connection
            url = f"{self.base_url}/stock/AAPL/quote"
            params = {"token": self.api_key}

            async with self.session.get(url, params=params) as response:
                if response.status == 200:
                    self.is_connected = True
                    logger.info("IEX Cloud connected successfully")
                else:
                    raise Exception(f"HTTP {response.status}")

        except Exception as e:
            self.last_error = e
            self.error_count += 1
            logger.error(f"IEX Cloud connection failed: {e}")

    async def subscribe_symbol(self, symbol: str, callback: Callable):
        """Subscribe to IEX Cloud real-time quotes"""
        if not self.is_connected:
            return

        if symbol not in self.polling_tasks:
            task = asyncio.create_task(self._poll_iex_symbol(symbol, callback))
            self.polling_tasks[symbol] = task
            self.subscriptions[symbol] = callback
            logger.info(f"IEX Cloud polling started for {symbol}")

    async def _poll_iex_symbol(self, symbol: str, callback: Callable):
        """Poll IEX Cloud for real-time quotes"""
        while self.is_connected and symbol in self.subscriptions:
            try:
                start_time = time.time()

                url = f"{self.base_url}/stock/{symbol}/quote"
                params = {"token": self.api_key}

                async with self.session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()

                        tick = MarketTick(
                            symbol=symbol,
                            timestamp=datetime.fromtimestamp(data.get("latestUpdate", 0) / 1000),
                            price=float(data.get("latestPrice", 0)),
                            volume=float(data.get("latestVolume", 0)),
                            bid=float(data.get("iexBidPrice", 0)) if data.get("iexBidPrice") else None,
                            ask=float(data.get("iexAskPrice", 0)) if data.get("iexAskPrice") else None,
                            source=self.source_name
                        )

                        await callback(tick)

                        # Update latency
                        latency_ms = (time.time() - start_time) * 1000
                        self.update_latency(latency_ms)

                await asyncio.sleep(1)  # 1 second polling

            except Exception as e:
                logger.error(f"IEX Cloud polling error for {symbol}: {e}")
                self.error_count += 1
                await asyncio.sleep(5)

# Yahoo Finance Fallback Source
class YahooFinanceDataSource(DataSourceManager):
    """Yahoo Finance fallback data source"""

    def __init__(self):
        super().__init__("yahoo_finance", priority=90)  # Low priority (fallback)
        self.polling_tasks = {}
        self.executor = ThreadPoolExecutor(max_workers=4)

    async def connect(self):
        """Initialize Yahoo Finance connection"""
        await self.initialize()
        self.is_connected = True
        logger.info("Yahoo Finance connected (fallback source)")

    async def subscribe_symbol(self, symbol: str, callback: Callable):
        """Subscribe to Yahoo Finance polling updates"""
        if symbol not in self.polling_tasks:
            task = asyncio.create_task(self._poll_yahoo_symbol(symbol, callback))
            self.polling_tasks[symbol] = task
            self.subscriptions[symbol] = callback
            logger.info(f"Yahoo Finance polling started for {symbol}")

    async def _poll_yahoo_symbol(self, symbol: str, callback: Callable):
        """Poll Yahoo Finance for data"""
        while self.is_connected and symbol in self.subscriptions:
            try:
                start_time = time.time()

                # Run yfinance in thread pool to avoid blocking
                loop = asyncio.get_event_loop()
                ticker_data = await loop.run_in_executor(
                    self.executor, self._get_yahoo_data, symbol
                )

                if ticker_data:
                    tick = MarketTick(
                        symbol=symbol,
                        timestamp=datetime.now(),
                        price=ticker_data.get("price", 0),
                        volume=ticker_data.get("volume", 0),
                        bid=ticker_data.get("bid"),
                        ask=ticker_data.get("ask"),
                        source=self.source_name
                    )

                    await callback(tick)

                    # Update latency
                    latency_ms = (time.time() - start_time) * 1000
                    self.update_latency(latency_ms)

                await asyncio.sleep(5)  # 5 second polling for fallback

            except Exception as e:
                logger.error(f"Yahoo Finance polling error for {symbol}: {e}")
                self.error_count += 1
                await asyncio.sleep(10)

    def _get_yahoo_data(self, symbol: str) -> dict:
        """Get data from Yahoo Finance (synchronous)"""
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.info

            return {
                "price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                "volume": info.get("volume", 0),
                "bid": info.get("bid"),
                "ask": info.get("ask")
            }
        except Exception as e:
            logger.warning(f"Yahoo Finance data error for {symbol}: {e}")
            return {}

    async def get_historical_data(self, symbol: str, timeframe: str, limit: int = 100) -> List[OHLCV]:
        """Get historical data from Yahoo Finance"""
        try:
            loop = asyncio.get_event_loop()
            data = await loop.run_in_executor(
                self.executor, self._get_yahoo_historical, symbol, timeframe, limit
            )
            return data
        except Exception as e:
            logger.error(f"Yahoo Finance historical data error: {e}")
            return []

    def _get_yahoo_historical(self, symbol: str, timeframe: str, limit: int) -> List[OHLCV]:
        """Get historical data from Yahoo Finance (synchronous)"""
        try:
            # Map timeframes
            period_map = {
                "1m": "1d", "5m": "5d", "15m": "5d", "1h": "5d", "1d": "1y"
            }
            interval_map = {
                "1m": "1m", "5m": "5m", "15m": "15m", "1h": "1h", "1d": "1d"
            }

            period = period_map.get(timeframe, "5d")
            interval = interval_map.get(timeframe, "15m")

            ticker = yf.Ticker(symbol)
            hist = ticker.history(period=period, interval=interval)

            candles = []
            for timestamp, row in hist.tail(limit).iterrows():
                candles.append(OHLCV(
                    symbol=symbol,
                    timestamp=timestamp.to_pydatetime(),
                    open=float(row['Open']),
                    high=float(row['High']),
                    low=float(row['Low']),
                    close=float(row['Close']),
                    volume=float(row['Volume']),
                    timeframe=timeframe
                ))

            return candles

        except Exception as e:
            logger.error(f"Yahoo Finance historical error: {e}")
            return []

# Data Source Factory
class DataSourceFactory:
    """Factory for creating and managing data sources"""

    @staticmethod
    def create_data_sources(config: dict) -> Dict[str, DataSourceManager]:
        """Create data sources based on configuration"""
        sources = {}

        # Binance (Crypto)
        if config.get("binance", {}).get("enabled", True):
            sources["binance"] = BinanceDataSource()

        # Alpha Vantage (Stocks/Forex)
        alpha_config = config.get("alpha_vantage", {})
        if alpha_config.get("enabled", False) and alpha_config.get("api_key"):
            sources["alpha_vantage"] = AlphaVantageDataSource(alpha_config["api_key"])

        # IEX Cloud (US Equities)
        iex_config = config.get("iex_cloud", {})
        if iex_config.get("enabled", False) and iex_config.get("api_key"):
            sources["iex_cloud"] = IEXCloudDataSource(
                iex_config["api_key"],
                iex_config.get("sandbox", False)
            )

        # Yahoo Finance (Fallback)
        if config.get("yahoo_finance", {}).get("enabled", True):
            sources["yahoo_finance"] = YahooFinanceDataSource()

        return sources

# Multi-Source Data Aggregator
class MultiSourceDataAggregator:
    """Aggregates data from multiple sources with quality scoring"""

    def __init__(self, sources: Dict[str, DataSourceManager]):
        self.sources = sources
        self.source_priorities = {}
        self.last_data = {}

    def get_best_source_for_symbol(self, symbol: str) -> Optional[DataSourceManager]:
        """Get the best data source for a symbol based on quality scores"""
        available_sources = [
            source for source in self.sources.values()
            if source.is_connected and (not source.supported_symbols or symbol in source.supported_symbols)
        ]

        if not available_sources:
            return None

        # Sort by priority and quality score
        available_sources.sort(key=lambda s: (s.priority, -s.data_quality_score))
        return available_sources[0]

    async def get_aggregated_data(self, symbol: str, callback: Callable):
        """Get aggregated data from the best available source"""
        best_source = self.get_best_source_for_symbol(symbol)

        if best_source:
            await best_source.subscribe_symbol(symbol, callback)
        else:
            logger.warning(f"No available data source for symbol {symbol}")

    def get_health_summary(self) -> dict:
        """Get health summary of all data sources"""
        return {
            "sources": {name: source.get_health_status() for name, source in self.sources.items()},
            "total_sources": len(self.sources),
            "connected_sources": len([s for s in self.sources.values() if s.is_connected]),
            "average_quality": np.mean([s.data_quality_score for s in self.sources.values()]) if self.sources else 0
        }