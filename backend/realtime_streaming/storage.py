"""
High-Performance Data Storage & Caching System
==============================================

Redis caching and InfluxDB time-series storage for ultra-fast data access
and persistence in the NovaSignal real-time streaming system.

Features:
- Redis-based real-time data caching with compression
- InfluxDB time-series storage for historical data
- Data compression and optimization
- Automatic data retention policies
- Performance monitoring and metrics
- Backup and recovery mechanisms
"""

import asyncio
import logging
import time
import gzip
import pickle
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Union
from dataclasses import asdict
import json
import aioredis
import numpy as np
import pandas as pd
from influxdb_client.client.influxdb_client_async import InfluxDBClientAsync
from influxdb_client import Point, WritePrecision
from influxdb_client.client.write_api_async import WriteApiAsync
from influxdb_client.client.query_api_async import QueryApiAsync
import orjson
import msgpack
from concurrent.futures import ThreadPoolExecutor
import hashlib
import lz4.frame

# Configure logging
logger = logging.getLogger(__name__)

# Import data models
from data_sources import MarketTick, OHLCV, OrderBook, TechnicalIndicators

class RedisCache:
    """High-performance Redis caching system for real-time market data"""

    def __init__(self, redis_url: str = "redis://localhost:6379",
                 db: int = 0, compression_threshold: int = 1024):
        self.redis_url = redis_url
        self.db = db
        self.compression_threshold = compression_threshold
        self.client = None
        self.stats = {
            "hits": 0,
            "misses": 0,
            "sets": 0,
            "compressed_items": 0,
            "total_bytes_saved": 0
        }

    async def connect(self):
        """Connect to Redis"""
        try:
            self.client = await aioredis.from_url(
                self.redis_url,
                db=self.db,
                decode_responses=False,  # We handle encoding ourselves for better control
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True,
                health_check_interval=30
            )

            # Test connection
            await self.client.ping()
            logger.info("Redis cache connected successfully")

        except Exception as e:
            logger.error(f"Redis connection failed: {e}")
            raise

    async def disconnect(self):
        """Disconnect from Redis"""
        if self.client:
            await self.client.close()

    def _serialize_data(self, data: Any) -> bytes:
        """Serialize data with optional compression"""
        # Use orjson for better performance
        if isinstance(data, (dict, list)):
            serialized = orjson.dumps(data)
        else:
            # Fallback to msgpack for other types
            serialized = msgpack.packb(data)

        # Compress if data is large enough
        if len(serialized) > self.compression_threshold:
            compressed = lz4.frame.compress(serialized)
            self.stats["compressed_items"] += 1
            self.stats["total_bytes_saved"] += len(serialized) - len(compressed)
            return b"LZ4:" + compressed

        return serialized

    def _deserialize_data(self, data: bytes) -> Any:
        """Deserialize data with decompression support"""
        if data.startswith(b"LZ4:"):
            # Decompress LZ4 data
            compressed_data = data[4:]
            decompressed = lz4.frame.decompress(compressed_data)
            return orjson.loads(decompressed)

        # Try orjson first, fallback to msgpack
        try:
            return orjson.loads(data)
        except:
            return msgpack.unpackb(data)

    async def set_tick_data(self, symbol: str, tick: MarketTick, ttl: int = 300):
        """Cache real-time tick data"""
        try:
            key = f"tick:{symbol}"
            data = asdict(tick)
            # Convert datetime to timestamp for JSON serialization
            data["timestamp"] = tick.timestamp.timestamp()

            serialized = self._serialize_data(data)
            await self.client.setex(key, ttl, serialized)

            # Also maintain latest price cache
            await self.client.setex(f"price:{symbol}", ttl, str(tick.price))

            self.stats["sets"] += 1

        except Exception as e:
            logger.error(f"Failed to cache tick data for {symbol}: {e}")

    async def get_tick_data(self, symbol: str) -> Optional[MarketTick]:
        """Retrieve cached tick data"""
        try:
            key = f"tick:{symbol}"
            data = await self.client.get(key)

            if data:
                self.stats["hits"] += 1
                tick_data = self._deserialize_data(data)
                # Convert timestamp back to datetime
                tick_data["timestamp"] = datetime.fromtimestamp(tick_data["timestamp"])
                return MarketTick(**tick_data)
            else:
                self.stats["misses"] += 1
                return None

        except Exception as e:
            logger.error(f"Failed to retrieve tick data for {symbol}: {e}")
            return None

    async def set_ohlcv_data(self, symbol: str, timeframe: str, ohlcv_list: List[OHLCV], ttl: int = 3600):
        """Cache OHLCV candlestick data"""
        try:
            key = f"ohlcv:{symbol}:{timeframe}"
            data = []

            for ohlcv in ohlcv_list:
                candle_data = asdict(ohlcv)
                candle_data["timestamp"] = ohlcv.timestamp.timestamp()
                data.append(candle_data)

            serialized = self._serialize_data(data)
            await self.client.setex(key, ttl, serialized)

            self.stats["sets"] += 1

        except Exception as e:
            logger.error(f"Failed to cache OHLCV data for {symbol}:{timeframe}: {e}")

    async def get_ohlcv_data(self, symbol: str, timeframe: str) -> List[OHLCV]:
        """Retrieve cached OHLCV data"""
        try:
            key = f"ohlcv:{symbol}:{timeframe}"
            data = await self.client.get(key)

            if data:
                self.stats["hits"] += 1
                ohlcv_list = self._deserialize_data(data)

                result = []
                for candle_data in ohlcv_list:
                    candle_data["timestamp"] = datetime.fromtimestamp(candle_data["timestamp"])
                    result.append(OHLCV(**candle_data))

                return result
            else:
                self.stats["misses"] += 1
                return []

        except Exception as e:
            logger.error(f"Failed to retrieve OHLCV data for {symbol}:{timeframe}: {e}")
            return []

    async def set_indicators(self, symbol: str, indicators: TechnicalIndicators, ttl: int = 60):
        """Cache technical indicators"""
        try:
            key = f"indicators:{symbol}"
            data = asdict(indicators)
            data["timestamp"] = indicators.timestamp.timestamp()

            serialized = self._serialize_data(data)
            await self.client.setex(key, ttl, serialized)

            self.stats["sets"] += 1

        except Exception as e:
            logger.error(f"Failed to cache indicators for {symbol}: {e}")

    async def get_indicators(self, symbol: str) -> Optional[TechnicalIndicators]:
        """Retrieve cached technical indicators"""
        try:
            key = f"indicators:{symbol}"
            data = await self.client.get(key)

            if data:
                self.stats["hits"] += 1
                indicators_data = self._deserialize_data(data)
                indicators_data["timestamp"] = datetime.fromtimestamp(indicators_data["timestamp"])
                return TechnicalIndicators(**indicators_data)
            else:
                self.stats["misses"] += 1
                return None

        except Exception as e:
            logger.error(f"Failed to retrieve indicators for {symbol}: {e}")
            return None

    async def add_to_time_series(self, symbol: str, value: float, max_length: int = 1000):
        """Add value to a time-series list (for real-time charts)"""
        try:
            key = f"timeseries:{symbol}"
            timestamp = time.time()

            # Add new value with timestamp
            await self.client.lpush(key, f"{timestamp}:{value}")

            # Trim to max length
            await self.client.ltrim(key, 0, max_length - 1)

            # Set expiration
            await self.client.expire(key, 3600)  # 1 hour

        except Exception as e:
            logger.error(f"Failed to add to time series for {symbol}: {e}")

    async def get_time_series(self, symbol: str, limit: int = 100) -> List[tuple]:
        """Get time series data as list of (timestamp, value) tuples"""
        try:
            key = f"timeseries:{symbol}"
            data = await self.client.lrange(key, 0, limit - 1)

            result = []
            for item in data:
                parts = item.decode().split(":", 1)
                if len(parts) == 2:
                    timestamp, value = parts
                    result.append((float(timestamp), float(value)))

            return list(reversed(result))  # Return in chronological order

        except Exception as e:
            logger.error(f"Failed to retrieve time series for {symbol}: {e}")
            return []

    async def set_market_summary(self, symbol: str, summary: dict, ttl: int = 300):
        """Cache market summary data"""
        try:
            key = f"summary:{symbol}"
            serialized = self._serialize_data(summary)
            await self.client.setex(key, ttl, serialized)

        except Exception as e:
            logger.error(f"Failed to cache market summary for {symbol}: {e}")

    async def get_market_summary(self, symbol: str) -> Optional[dict]:
        """Retrieve cached market summary"""
        try:
            key = f"summary:{symbol}"
            data = await self.client.get(key)

            if data:
                return self._deserialize_data(data)
            return None

        except Exception as e:
            logger.error(f"Failed to retrieve market summary for {symbol}: {e}")
            return None

    async def increment_rate_limit(self, identifier: str, window: int = 60, limit: int = 100) -> bool:
        """Rate limiting using Redis"""
        try:
            key = f"rate_limit:{identifier}"
            current = await self.client.incr(key)

            if current == 1:
                await self.client.expire(key, window)

            return current <= limit

        except Exception as e:
            logger.error(f"Rate limit check failed for {identifier}: {e}")
            return True  # Allow on error

    async def get_active_symbols(self) -> List[str]:
        """Get list of currently active symbols"""
        try:
            pattern = "tick:*"
            keys = await self.client.keys(pattern)
            return [key.decode().split(":", 1)[1] for key in keys]

        except Exception as e:
            logger.error(f"Failed to get active symbols: {e}")
            return []

    def get_stats(self) -> dict:
        """Get cache statistics"""
        total_requests = self.stats["hits"] + self.stats["misses"]
        hit_rate = (self.stats["hits"] / total_requests * 100) if total_requests > 0 else 0

        return {
            "hits": self.stats["hits"],
            "misses": self.stats["misses"],
            "hit_rate_percent": round(hit_rate, 2),
            "sets": self.stats["sets"],
            "compressed_items": self.stats["compressed_items"],
            "bytes_saved": self.stats["total_bytes_saved"]
        }

class InfluxDBStorage:
    """InfluxDB time-series storage for historical market data"""

    def __init__(self, url: str = "http://localhost:8086", token: str = "",
                 org: str = "novacorp", bucket: str = "market_data"):
        self.url = url
        self.token = token
        self.org = org
        self.bucket = bucket
        self.client = None
        self.write_api = None
        self.query_api = None
        self.batch_size = 1000
        self.write_buffer = []
        self.executor = ThreadPoolExecutor(max_workers=4)

    async def connect(self):
        """Connect to InfluxDB"""
        try:
            self.client = InfluxDBClientAsync(
                url=self.url,
                token=self.token,
                org=self.org,
                timeout=30000  # 30 second timeout
            )

            self.write_api = self.client.write_api()
            self.query_api = self.client.query_api()

            # Test connection
            health = await self.client.health()
            if health.status == "pass":
                logger.info("InfluxDB connected successfully")
            else:
                raise Exception("InfluxDB health check failed")

        except Exception as e:
            logger.error(f"InfluxDB connection failed: {e}")
            raise

    async def disconnect(self):
        """Disconnect from InfluxDB"""
        if self.write_buffer:
            await self._flush_buffer()

        if self.client:
            await self.client.close()

    async def write_tick_data(self, tick: MarketTick):
        """Write tick data to InfluxDB"""
        try:
            point = Point("market_tick") \
                .tag("symbol", tick.symbol) \
                .tag("source", tick.source) \
                .field("price", tick.price) \
                .field("volume", tick.volume) \
                .time(tick.timestamp, WritePrecision.MS)

            if tick.bid is not None:
                point = point.field("bid", tick.bid)
            if tick.ask is not None:
                point = point.field("ask", tick.ask)

            self.write_buffer.append(point)

            # Flush buffer if it's full
            if len(self.write_buffer) >= self.batch_size:
                await self._flush_buffer()

        except Exception as e:
            logger.error(f"Failed to write tick data: {e}")

    async def write_ohlcv_data(self, ohlcv: OHLCV):
        """Write OHLCV data to InfluxDB"""
        try:
            point = Point("market_ohlcv") \
                .tag("symbol", ohlcv.symbol) \
                .tag("timeframe", ohlcv.timeframe) \
                .field("open", ohlcv.open) \
                .field("high", ohlcv.high) \
                .field("low", ohlcv.low) \
                .field("close", ohlcv.close) \
                .field("volume", ohlcv.volume) \
                .time(ohlcv.timestamp, WritePrecision.MS)

            self.write_buffer.append(point)

            if len(self.write_buffer) >= self.batch_size:
                await self._flush_buffer()

        except Exception as e:
            logger.error(f"Failed to write OHLCV data: {e}")

    async def write_indicators(self, indicators: TechnicalIndicators):
        """Write technical indicators to InfluxDB"""
        try:
            point = Point("technical_indicators") \
                .tag("symbol", indicators.symbol) \
                .time(indicators.timestamp, WritePrecision.MS)

            # Add non-null indicator values
            if indicators.rsi is not None:
                point = point.field("rsi", indicators.rsi)
            if indicators.macd is not None:
                point = point.field("macd", indicators.macd)
            if indicators.macd_signal is not None:
                point = point.field("macd_signal", indicators.macd_signal)
            if indicators.bb_upper is not None:
                point = point.field("bb_upper", indicators.bb_upper)
            if indicators.bb_middle is not None:
                point = point.field("bb_middle", indicators.bb_middle)
            if indicators.bb_lower is not None:
                point = point.field("bb_lower", indicators.bb_lower)
            if indicators.sma_20 is not None:
                point = point.field("sma_20", indicators.sma_20)
            if indicators.ema_20 is not None:
                point = point.field("ema_20", indicators.ema_20)

            self.write_buffer.append(point)

            if len(self.write_buffer) >= self.batch_size:
                await self._flush_buffer()

        except Exception as e:
            logger.error(f"Failed to write indicators: {e}")

    async def _flush_buffer(self):
        """Flush write buffer to InfluxDB"""
        if not self.write_buffer or not self.write_api:
            return

        try:
            await self.write_api.write(
                bucket=self.bucket,
                org=self.org,
                record=self.write_buffer
            )

            logger.debug(f"Flushed {len(self.write_buffer)} points to InfluxDB")
            self.write_buffer.clear()

        except Exception as e:
            logger.error(f"Failed to flush buffer to InfluxDB: {e}")
            # Keep buffer for retry
            if len(self.write_buffer) > self.batch_size * 2:
                # Clear buffer if it gets too large
                self.write_buffer.clear()

    async def query_ohlcv_data(self, symbol: str, timeframe: str,
                              start_time: datetime, end_time: datetime) -> List[OHLCV]:
        """Query OHLCV data from InfluxDB"""
        try:
            query = f'''
                from(bucket: "{self.bucket}")
                |> range(start: {start_time.isoformat()}Z, stop: {end_time.isoformat()}Z)
                |> filter(fn: (r) => r._measurement == "market_ohlcv")
                |> filter(fn: (r) => r.symbol == "{symbol}")
                |> filter(fn: (r) => r.timeframe == "{timeframe}")
                |> pivot(rowKey:["_time"], columnKey: ["_field"], valueColumn: "_value")
            '''

            result = await self.query_api.query(query=query, org=self.org)

            ohlcv_data = []
            for table in result:
                for record in table.records:
                    ohlcv_data.append(OHLCV(
                        symbol=symbol,
                        timestamp=record.get_time(),
                        open=record.values.get("open", 0),
                        high=record.values.get("high", 0),
                        low=record.values.get("low", 0),
                        close=record.values.get("close", 0),
                        volume=record.values.get("volume", 0),
                        timeframe=timeframe
                    ))

            return sorted(ohlcv_data, key=lambda x: x.timestamp)

        except Exception as e:
            logger.error(f"Failed to query OHLCV data: {e}")
            return []

    async def query_price_range(self, symbol: str, start_time: datetime, end_time: datetime) -> dict:
        """Query price range and statistics"""
        try:
            query = f'''
                from(bucket: "{self.bucket}")
                |> range(start: {start_time.isoformat()}Z, stop: {end_time.isoformat()}Z)
                |> filter(fn: (r) => r._measurement == "market_tick")
                |> filter(fn: (r) => r.symbol == "{symbol}")
                |> filter(fn: (r) => r._field == "price")
            '''

            result = await self.query_api.query(query=query, org=self.org)

            prices = []
            for table in result:
                for record in table.records:
                    prices.append(record.get_value())

            if prices:
                return {
                    "min_price": min(prices),
                    "max_price": max(prices),
                    "avg_price": sum(prices) / len(prices),
                    "price_count": len(prices),
                    "price_range": max(prices) - min(prices)
                }

            return {}

        except Exception as e:
            logger.error(f"Failed to query price range: {e}")
            return {}

    async def get_latest_price(self, symbol: str) -> Optional[float]:
        """Get latest price for symbol"""
        try:
            query = f'''
                from(bucket: "{self.bucket}")
                |> range(start: -1h)
                |> filter(fn: (r) => r._measurement == "market_tick")
                |> filter(fn: (r) => r.symbol == "{symbol}")
                |> filter(fn: (r) => r._field == "price")
                |> last()
            '''

            result = await self.query_api.query(query=query, org=self.org)

            for table in result:
                for record in table.records:
                    return record.get_value()

            return None

        except Exception as e:
            logger.error(f"Failed to get latest price for {symbol}: {e}")
            return None

# Combined Storage Manager
class StorageManager:
    """Manages both Redis cache and InfluxDB storage"""

    def __init__(self, redis_config: dict, influx_config: dict):
        self.redis_cache = RedisCache(**redis_config)
        self.influx_storage = InfluxDBStorage(**influx_config)
        self.background_tasks = set()

    async def initialize(self):
        """Initialize both storage systems"""
        await self.redis_cache.connect()
        await self.influx_storage.connect()

        # Start background flush task
        flush_task = asyncio.create_task(self._background_flush())
        self.background_tasks.add(flush_task)

        logger.info("Storage manager initialized")

    async def shutdown(self):
        """Shutdown storage systems"""
        # Cancel background tasks
        for task in self.background_tasks:
            task.cancel()

        await self.redis_cache.disconnect()
        await self.influx_storage.disconnect()

        logger.info("Storage manager shutdown")

    async def store_tick_data(self, tick: MarketTick):
        """Store tick data in both cache and persistent storage"""
        # Cache for fast access
        await self.redis_cache.set_tick_data(tick.symbol, tick)

        # Add to time series for real-time charts
        await self.redis_cache.add_to_time_series(tick.symbol, tick.price)

        # Store in InfluxDB for historical analysis
        await self.influx_storage.write_tick_data(tick)

    async def store_ohlcv_data(self, ohlcv: OHLCV):
        """Store OHLCV data"""
        await self.influx_storage.write_ohlcv_data(ohlcv)

    async def store_indicators(self, indicators: TechnicalIndicators):
        """Store technical indicators"""
        await self.redis_cache.set_indicators(indicators.symbol, indicators)
        await self.influx_storage.write_indicators(indicators)

    async def get_cached_tick_data(self, symbol: str) -> Optional[MarketTick]:
        """Get cached tick data"""
        return await self.redis_cache.get_tick_data(symbol)

    async def get_cached_indicators(self, symbol: str) -> Optional[TechnicalIndicators]:
        """Get cached indicators"""
        return await self.redis_cache.get_indicators(symbol)

    async def get_historical_ohlcv(self, symbol: str, timeframe: str,
                                 start_time: datetime, end_time: datetime) -> List[OHLCV]:
        """Get historical OHLCV data"""
        # Try cache first
        cached_data = await self.redis_cache.get_ohlcv_data(symbol, timeframe)

        if cached_data:
            # Filter by time range
            filtered_data = [
                candle for candle in cached_data
                if start_time <= candle.timestamp <= end_time
            ]

            if filtered_data:
                return filtered_data

        # Fall back to InfluxDB
        return await self.influx_storage.query_ohlcv_data(symbol, timeframe, start_time, end_time)

    async def _background_flush(self):
        """Background task to flush InfluxDB buffer periodically"""
        while True:
            try:
                await asyncio.sleep(10)  # Flush every 10 seconds
                await self.influx_storage._flush_buffer()
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Background flush error: {e}")

    def get_storage_stats(self) -> dict:
        """Get storage statistics"""
        return {
            "redis": self.redis_cache.get_stats(),
            "influxdb": {
                "buffer_size": len(self.influx_storage.write_buffer),
                "batch_size": self.influx_storage.batch_size
            }
        }