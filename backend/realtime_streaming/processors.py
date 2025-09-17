"""
Real-Time Data Processing & Aggregation System
==============================================

Advanced data processing pipeline for real-time market data with technical indicators,
pattern recognition, and multi-timeframe aggregation for NovaSignal.

Features:
- Real-time OHLCV aggregation from tick data
- Technical indicator calculations (RSI, MACD, Bollinger Bands, etc.)
- Chart pattern recognition
- Multi-timeframe data generation
- Data quality monitoring and validation
- Performance optimization with numpy/pandas
"""

import asyncio
import logging
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any, Tuple
from dataclasses import dataclass, asdict
from collections import deque, defaultdict
import numpy as np
import pandas as pd
import talib
from concurrent.futures import ThreadPoolExecutor
import threading

# Configure logging
logger = logging.getLogger(__name__)

# Import data models
from data_sources import MarketTick, OHLCV, TechnicalIndicators

@dataclass
class AggregatedData:
    """Aggregated market data with multiple timeframes"""
    symbol: str
    timestamp: datetime
    price: float
    volume: float
    indicators: TechnicalIndicators
    ohlcv_1m: Optional[OHLCV] = None
    ohlcv_5m: Optional[OHLCV] = None
    ohlcv_15m: Optional[OHLCV] = None
    ohlcv_1h: Optional[OHLCV] = None
    pattern_signals: Optional[Dict[str, Any]] = None

@dataclass
class MarketAlert:
    """Market alert/signal"""
    symbol: str
    timestamp: datetime
    alert_type: str  # "price_breakout", "volume_spike", "pattern_match", etc.
    severity: str  # "low", "medium", "high", "critical"
    message: str
    data: dict

class TimeframeAggregator:
    """Aggregates tick data into OHLCV candles for different timeframes"""

    def __init__(self):
        self.candle_buffers: Dict[str, Dict[str, Dict]] = defaultdict(lambda: defaultdict(dict))
        self.timeframe_seconds = {
            "1m": 60,
            "5m": 300,
            "15m": 900,
            "1h": 3600,
            "1d": 86400
        }

    def add_tick(self, tick: MarketTick) -> List[OHLCV]:
        """Add tick data and return completed candles"""
        completed_candles = []

        for timeframe, seconds in self.timeframe_seconds.items():
            candle = self._update_candle(tick, timeframe, seconds)
            if candle:
                completed_candles.append(candle)

        return completed_candles

    def _update_candle(self, tick: MarketTick, timeframe: str, interval_seconds: int) -> Optional[OHLCV]:
        """Update candle for specific timeframe"""
        symbol = tick.symbol
        timestamp = tick.timestamp

        # Calculate candle start time
        candle_start = self._get_candle_start_time(timestamp, interval_seconds)
        candle_key = f"{symbol}:{timeframe}:{candle_start.timestamp()}"

        # Get or create candle buffer
        if candle_key not in self.candle_buffers[symbol][timeframe]:
            self.candle_buffers[symbol][timeframe][candle_key] = {
                "start_time": candle_start,
                "open": tick.price,
                "high": tick.price,
                "low": tick.price,
                "close": tick.price,
                "volume": 0,
                "tick_count": 0
            }

        candle_data = self.candle_buffers[symbol][timeframe][candle_key]

        # Update candle
        candle_data["high"] = max(candle_data["high"], tick.price)
        candle_data["low"] = min(candle_data["low"], tick.price)
        candle_data["close"] = tick.price
        candle_data["volume"] += tick.volume
        candle_data["tick_count"] += 1

        # Check if candle is complete
        next_candle_start = candle_start + timedelta(seconds=interval_seconds)
        if timestamp >= next_candle_start:
            # Candle is complete
            completed_candle = OHLCV(
                symbol=symbol,
                timestamp=candle_start,
                open=candle_data["open"],
                high=candle_data["high"],
                low=candle_data["low"],
                close=candle_data["close"],
                volume=candle_data["volume"],
                timeframe=timeframe
            )

            # Remove from buffer
            del self.candle_buffers[symbol][timeframe][candle_key]

            return completed_candle

        return None

    def _get_candle_start_time(self, timestamp: datetime, interval_seconds: int) -> datetime:
        """Get the start time of the candle for given timestamp"""
        epoch_seconds = int(timestamp.timestamp())
        candle_start_seconds = (epoch_seconds // interval_seconds) * interval_seconds
        return datetime.fromtimestamp(candle_start_seconds)

    def get_current_candle(self, symbol: str, timeframe: str) -> Optional[Dict]:
        """Get current incomplete candle data"""
        candles = self.candle_buffers.get(symbol, {}).get(timeframe, {})
        if candles:
            # Return the most recent candle
            return max(candles.values(), key=lambda x: x["start_time"])
        return None

class TechnicalIndicatorProcessor:
    """Calculates technical indicators in real-time"""

    def __init__(self, max_buffer_size: int = 500):
        self.max_buffer_size = max_buffer_size
        self.price_buffers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_buffer_size))
        self.volume_buffers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_buffer_size))
        self.high_buffers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_buffer_size))
        self.low_buffers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_buffer_size))
        self.executor = ThreadPoolExecutor(max_workers=4)

    def add_price_data(self, symbol: str, price: float, volume: float,
                      high: Optional[float] = None, low: Optional[float] = None):
        """Add new price data point"""
        self.price_buffers[symbol].append(price)
        self.volume_buffers[symbol].append(volume)

        if high is not None:
            self.high_buffers[symbol].append(high)
        else:
            self.high_buffers[symbol].append(price)

        if low is not None:
            self.low_buffers[symbol].append(low)
        else:
            self.low_buffers[symbol].append(price)

    async def calculate_indicators(self, symbol: str) -> TechnicalIndicators:
        """Calculate all technical indicators for symbol"""
        try:
            # Run in thread pool to avoid blocking event loop
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                self.executor, self._calculate_indicators_sync, symbol
            )
        except Exception as e:
            logger.error(f"Error calculating indicators for {symbol}: {e}")
            return TechnicalIndicators(symbol=symbol, timestamp=datetime.now())

    def _calculate_indicators_sync(self, symbol: str) -> TechnicalIndicators:
        """Synchronous indicator calculation using TA-Lib"""
        prices = np.array(list(self.price_buffers[symbol]))
        volumes = np.array(list(self.volume_buffers[symbol]))
        highs = np.array(list(self.high_buffers[symbol]))
        lows = np.array(list(self.low_buffers[symbol]))

        indicators = TechnicalIndicators(symbol=symbol, timestamp=datetime.now())

        if len(prices) < 2:
            return indicators

        try:
            # RSI (14 period)
            if len(prices) >= 14:
                rsi_values = talib.RSI(prices, timeperiod=14)
                if not np.isnan(rsi_values[-1]):
                    indicators.rsi = float(rsi_values[-1])

            # MACD
            if len(prices) >= 26:
                macd, signal, histogram = talib.MACD(prices)
                if not np.isnan(macd[-1]):
                    indicators.macd = float(macd[-1])
                if not np.isnan(signal[-1]):
                    indicators.macd_signal = float(signal[-1])
                if not np.isnan(histogram[-1]):
                    indicators.macd_histogram = float(histogram[-1])

            # Bollinger Bands
            if len(prices) >= 20:
                bb_upper, bb_middle, bb_lower = talib.BBANDS(prices, timeperiod=20)
                if not np.isnan(bb_upper[-1]):
                    indicators.bb_upper = float(bb_upper[-1])
                    indicators.bb_middle = float(bb_middle[-1])
                    indicators.bb_lower = float(bb_lower[-1])

            # Moving Averages
            if len(prices) >= 20:
                sma_20 = talib.SMA(prices, timeperiod=20)
                ema_20 = talib.EMA(prices, timeperiod=20)

                if not np.isnan(sma_20[-1]):
                    indicators.sma_20 = float(sma_20[-1])
                if not np.isnan(ema_20[-1]):
                    indicators.ema_20 = float(ema_20[-1])

            # Volume SMA
            if len(volumes) >= 20:
                volume_sma = talib.SMA(volumes, timeperiod=20)
                if not np.isnan(volume_sma[-1]):
                    indicators.volume_sma = float(volume_sma[-1])

        except Exception as e:
            logger.error(f"TA-Lib calculation error for {symbol}: {e}")

        return indicators

class PatternRecognitionProcessor:
    """Recognizes chart patterns and trading signals"""

    def __init__(self):
        self.pattern_buffers: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        self.pattern_cache: Dict[str, Dict] = defaultdict(dict)

    def add_ohlcv_data(self, ohlcv: OHLCV):
        """Add OHLCV data for pattern analysis"""
        key = f"{ohlcv.symbol}:{ohlcv.timeframe}"
        self.pattern_buffers[key].append(ohlcv)

    def detect_patterns(self, symbol: str, timeframe: str) -> Dict[str, Any]:
        """Detect chart patterns"""
        key = f"{symbol}:{timeframe}"
        buffer = self.pattern_buffers[key]

        if len(buffer) < 20:
            return {}

        patterns = {}

        try:
            # Convert to numpy arrays
            opens = np.array([candle.open for candle in buffer])
            highs = np.array([candle.high for candle in buffer])
            lows = np.array([candle.low for candle in buffer])
            closes = np.array([candle.close for candle in buffer])

            # Candlestick patterns using TA-Lib
            patterns.update(self._detect_candlestick_patterns(opens, highs, lows, closes))

            # Support/Resistance levels
            patterns.update(self._detect_support_resistance(highs, lows, closes))

            # Trend analysis
            patterns.update(self._detect_trends(closes))

            # Volume analysis
            volumes = np.array([candle.volume for candle in buffer])
            patterns.update(self._analyze_volume_patterns(volumes, closes))

        except Exception as e:
            logger.error(f"Pattern detection error for {symbol}: {e}")

        return patterns

    def _detect_candlestick_patterns(self, opens: np.ndarray, highs: np.ndarray,
                                   lows: np.ndarray, closes: np.ndarray) -> Dict[str, Any]:
        """Detect candlestick patterns"""
        patterns = {}

        try:
            # Major reversal patterns
            hammer = talib.CDLHAMMER(opens, highs, lows, closes)
            doji = talib.CDLDOJI(opens, highs, lows, closes)
            engulfing = talib.CDLENGULFING(opens, highs, lows, closes)
            shooting_star = talib.CDLSHOOTINGSTAR(opens, highs, lows, closes)

            # Check for recent patterns (last 5 candles)
            recent_patterns = []

            if np.any(hammer[-5:] != 0):
                recent_patterns.append("hammer")
            if np.any(doji[-5:] != 0):
                recent_patterns.append("doji")
            if np.any(engulfing[-5:] != 0):
                recent_patterns.append("engulfing")
            if np.any(shooting_star[-5:] != 0):
                recent_patterns.append("shooting_star")

            if recent_patterns:
                patterns["candlestick_patterns"] = recent_patterns

        except Exception as e:
            logger.error(f"Candlestick pattern detection error: {e}")

        return patterns

    def _detect_support_resistance(self, highs: np.ndarray, lows: np.ndarray,
                                 closes: np.ndarray) -> Dict[str, Any]:
        """Detect support and resistance levels"""
        patterns = {}

        try:
            # Find recent highs and lows
            window = 10
            if len(highs) >= window * 2:
                # Resistance levels (recent highs)
                recent_highs = []
                for i in range(window, len(highs) - window):
                    if highs[i] == np.max(highs[i-window:i+window]):
                        recent_highs.append(highs[i])

                # Support levels (recent lows)
                recent_lows = []
                for i in range(window, len(lows) - window):
                    if lows[i] == np.min(lows[i-window:i+window]):
                        recent_lows.append(lows[i])

                if recent_highs:
                    patterns["resistance_levels"] = sorted(recent_highs[-3:], reverse=True)  # Top 3
                if recent_lows:
                    patterns["support_levels"] = sorted(recent_lows[-3:])  # Bottom 3

                # Check for breakouts
                current_price = closes[-1]
                if recent_highs and current_price > max(recent_highs):
                    patterns["breakout"] = "resistance_broken"
                elif recent_lows and current_price < min(recent_lows):
                    patterns["breakout"] = "support_broken"

        except Exception as e:
            logger.error(f"Support/Resistance detection error: {e}")

        return patterns

    def _detect_trends(self, closes: np.ndarray) -> Dict[str, Any]:
        """Detect trend patterns"""
        patterns = {}

        try:
            if len(closes) >= 20:
                # Simple trend detection using linear regression
                x = np.arange(len(closes))
                coeffs = np.polyfit(x[-20:], closes[-20:], 1)
                slope = coeffs[0]

                # Classify trend
                if slope > 0.01:  # Threshold for uptrend
                    patterns["trend"] = "uptrend"
                    patterns["trend_strength"] = min(abs(slope) * 1000, 100)  # Normalize to 0-100
                elif slope < -0.01:  # Threshold for downtrend
                    patterns["trend"] = "downtrend"
                    patterns["trend_strength"] = min(abs(slope) * 1000, 100)
                else:
                    patterns["trend"] = "sideways"
                    patterns["trend_strength"] = 0

                # Trend reversal detection
                short_slope = np.polyfit(x[-10:], closes[-10:], 1)[0]
                if patterns["trend"] == "uptrend" and short_slope < -0.005:
                    patterns["potential_reversal"] = "bearish"
                elif patterns["trend"] == "downtrend" and short_slope > 0.005:
                    patterns["potential_reversal"] = "bullish"

        except Exception as e:
            logger.error(f"Trend detection error: {e}")

        return patterns

    def _analyze_volume_patterns(self, volumes: np.ndarray, closes: np.ndarray) -> Dict[str, Any]:
        """Analyze volume patterns"""
        patterns = {}

        try:
            if len(volumes) >= 20:
                # Volume moving average
                volume_ma = np.mean(volumes[-20:])
                current_volume = volumes[-1]

                # Volume spike detection
                if current_volume > volume_ma * 2:
                    patterns["volume_spike"] = True
                    patterns["volume_spike_ratio"] = float(current_volume / volume_ma)

                # Price-volume divergence
                price_change = (closes[-1] - closes[-10]) / closes[-10]
                volume_change = (np.mean(volumes[-5:]) - np.mean(volumes[-15:-10])) / np.mean(volumes[-15:-10])

                if price_change > 0.02 and volume_change < -0.2:
                    patterns["divergence"] = "bearish_volume_divergence"
                elif price_change < -0.02 and volume_change < -0.2:
                    patterns["divergence"] = "bullish_volume_divergence"

        except Exception as e:
            logger.error(f"Volume analysis error: {e}")

        return patterns

class AlertProcessor:
    """Processes market data to generate alerts and signals"""

    def __init__(self):
        self.alert_callbacks: List[Callable] = []
        self.price_thresholds: Dict[str, Dict] = defaultdict(dict)
        self.volume_thresholds: Dict[str, float] = {}

    def add_alert_callback(self, callback: Callable):
        """Add callback for alert notifications"""
        self.alert_callbacks.append(callback)

    def set_price_alert(self, symbol: str, price_level: float, alert_type: str):
        """Set price alert for symbol"""
        self.price_thresholds[symbol][alert_type] = price_level

    def set_volume_threshold(self, symbol: str, volume_threshold: float):
        """Set volume threshold for symbol"""
        self.volume_thresholds[symbol] = volume_threshold

    async def process_tick(self, tick: MarketTick, indicators: TechnicalIndicators, patterns: Dict[str, Any]):
        """Process tick data for alerts"""
        alerts = []

        # Price alerts
        alerts.extend(self._check_price_alerts(tick))

        # Volume alerts
        alerts.extend(self._check_volume_alerts(tick))

        # Technical indicator alerts
        alerts.extend(self._check_indicator_alerts(tick, indicators))

        # Pattern alerts
        alerts.extend(self._check_pattern_alerts(tick, patterns))

        # Send alerts
        for alert in alerts:
            await self._send_alert(alert)

    def _check_price_alerts(self, tick: MarketTick) -> List[MarketAlert]:
        """Check for price-based alerts"""
        alerts = []
        symbol_thresholds = self.price_thresholds.get(tick.symbol, {})

        for alert_type, threshold in symbol_thresholds.items():
            if alert_type == "price_above" and tick.price > threshold:
                alerts.append(MarketAlert(
                    symbol=tick.symbol,
                    timestamp=tick.timestamp,
                    alert_type="price_breakout",
                    severity="medium",
                    message=f"{tick.symbol} price broke above {threshold}",
                    data={"price": tick.price, "threshold": threshold}
                ))
            elif alert_type == "price_below" and tick.price < threshold:
                alerts.append(MarketAlert(
                    symbol=tick.symbol,
                    timestamp=tick.timestamp,
                    alert_type="price_breakdown",
                    severity="medium",
                    message=f"{tick.symbol} price broke below {threshold}",
                    data={"price": tick.price, "threshold": threshold}
                ))

        return alerts

    def _check_volume_alerts(self, tick: MarketTick) -> List[MarketAlert]:
        """Check for volume-based alerts"""
        alerts = []
        threshold = self.volume_thresholds.get(tick.symbol)

        if threshold and tick.volume > threshold:
            alerts.append(MarketAlert(
                symbol=tick.symbol,
                timestamp=tick.timestamp,
                alert_type="volume_spike",
                severity="high",
                message=f"{tick.symbol} volume spike: {tick.volume:.2f}",
                data={"volume": tick.volume, "threshold": threshold}
            ))

        return alerts

    def _check_indicator_alerts(self, tick: MarketTick, indicators: TechnicalIndicators) -> List[MarketAlert]:
        """Check for technical indicator alerts"""
        alerts = []

        # RSI overbought/oversold
        if indicators.rsi is not None:
            if indicators.rsi > 80:
                alerts.append(MarketAlert(
                    symbol=tick.symbol,
                    timestamp=tick.timestamp,
                    alert_type="rsi_overbought",
                    severity="medium",
                    message=f"{tick.symbol} RSI overbought: {indicators.rsi:.1f}",
                    data={"rsi": indicators.rsi}
                ))
            elif indicators.rsi < 20:
                alerts.append(MarketAlert(
                    symbol=tick.symbol,
                    timestamp=tick.timestamp,
                    alert_type="rsi_oversold",
                    severity="medium",
                    message=f"{tick.symbol} RSI oversold: {indicators.rsi:.1f}",
                    data={"rsi": indicators.rsi}
                ))

        # MACD crossover
        if indicators.macd is not None and indicators.macd_signal is not None:
            if indicators.macd > indicators.macd_signal and indicators.macd_histogram and indicators.macd_histogram > 0:
                alerts.append(MarketAlert(
                    symbol=tick.symbol,
                    timestamp=tick.timestamp,
                    alert_type="macd_bullish_crossover",
                    severity="high",
                    message=f"{tick.symbol} MACD bullish crossover",
                    data={"macd": indicators.macd, "signal": indicators.macd_signal}
                ))

        return alerts

    def _check_pattern_alerts(self, tick: MarketTick, patterns: Dict[str, Any]) -> List[MarketAlert]:
        """Check for pattern-based alerts"""
        alerts = []

        # Breakout alerts
        if patterns.get("breakout"):
            severity = "high" if "resistance" in patterns["breakout"] else "medium"
            alerts.append(MarketAlert(
                symbol=tick.symbol,
                timestamp=tick.timestamp,
                alert_type="pattern_breakout",
                severity=severity,
                message=f"{tick.symbol} {patterns['breakout']}",
                data=patterns
            ))

        # Candlestick patterns
        if patterns.get("candlestick_patterns"):
            alerts.append(MarketAlert(
                symbol=tick.symbol,
                timestamp=tick.timestamp,
                alert_type="candlestick_pattern",
                severity="low",
                message=f"{tick.symbol} candlestick patterns: {patterns['candlestick_patterns']}",
                data=patterns
            ))

        return alerts

    async def _send_alert(self, alert: MarketAlert):
        """Send alert to all registered callbacks"""
        for callback in self.alert_callbacks:
            try:
                await callback(alert)
            except Exception as e:
                logger.error(f"Error sending alert: {e}")

# Main Data Processing Pipeline
class RealTimeDataProcessor:
    """Main real-time data processing pipeline"""

    def __init__(self, storage_manager):
        self.storage_manager = storage_manager
        self.timeframe_aggregator = TimeframeAggregator()
        self.indicator_processor = TechnicalIndicatorProcessor()
        self.pattern_processor = PatternRecognitionProcessor()
        self.alert_processor = AlertProcessor()
        self.processing_stats = {
            "ticks_processed": 0,
            "candles_generated": 0,
            "alerts_sent": 0,
            "processing_time_total": 0,
            "start_time": time.time()
        }

    async def process_tick(self, tick: MarketTick) -> AggregatedData:
        """Process incoming tick data through the full pipeline"""
        start_time = time.time()

        try:
            # Store raw tick data
            await self.storage_manager.store_tick_data(tick)

            # Update price buffers for indicators
            self.indicator_processor.add_price_data(tick.symbol, tick.price, tick.volume)

            # Generate OHLCV candles
            completed_candles = self.timeframe_aggregator.add_tick(tick)

            # Store completed candles
            for candle in completed_candles:
                await self.storage_manager.store_ohlcv_data(candle)
                self.pattern_processor.add_ohlcv_data(candle)
                self.processing_stats["candles_generated"] += 1

            # Calculate technical indicators
            indicators = await self.indicator_processor.calculate_indicators(tick.symbol)
            await self.storage_manager.store_indicators(indicators)

            # Detect patterns (for 15m timeframe)
            patterns = self.pattern_processor.detect_patterns(tick.symbol, "15m")

            # Process alerts
            await self.alert_processor.process_tick(tick, indicators, patterns)

            # Create aggregated data response
            aggregated_data = AggregatedData(
                symbol=tick.symbol,
                timestamp=tick.timestamp,
                price=tick.price,
                volume=tick.volume,
                indicators=indicators,
                pattern_signals=patterns
            )

            # Add current candles for different timeframes
            for timeframe in ["1m", "5m", "15m", "1h"]:
                current_candle = self.timeframe_aggregator.get_current_candle(tick.symbol, timeframe)
                if current_candle:
                    ohlcv = OHLCV(
                        symbol=tick.symbol,
                        timestamp=current_candle["start_time"],
                        open=current_candle["open"],
                        high=current_candle["high"],
                        low=current_candle["low"],
                        close=current_candle["close"],
                        volume=current_candle["volume"],
                        timeframe=timeframe
                    )

                    if timeframe == "1m":
                        aggregated_data.ohlcv_1m = ohlcv
                    elif timeframe == "5m":
                        aggregated_data.ohlcv_5m = ohlcv
                    elif timeframe == "15m":
                        aggregated_data.ohlcv_15m = ohlcv
                    elif timeframe == "1h":
                        aggregated_data.ohlcv_1h = ohlcv

            # Update processing statistics
            processing_time = time.time() - start_time
            self.processing_stats["ticks_processed"] += 1
            self.processing_stats["processing_time_total"] += processing_time

            return aggregated_data

        except Exception as e:
            logger.error(f"Error processing tick for {tick.symbol}: {e}")
            # Return minimal aggregated data on error
            return AggregatedData(
                symbol=tick.symbol,
                timestamp=tick.timestamp,
                price=tick.price,
                volume=tick.volume,
                indicators=TechnicalIndicators(symbol=tick.symbol, timestamp=tick.timestamp)
            )

    def add_alert_callback(self, callback: Callable):
        """Add alert callback"""
        self.alert_processor.add_alert_callback(callback)

    def set_price_alert(self, symbol: str, price_level: float, alert_type: str):
        """Set price alert"""
        self.alert_processor.set_price_alert(symbol, price_level, alert_type)

    def get_processing_stats(self) -> Dict[str, Any]:
        """Get processing performance statistics"""
        uptime = time.time() - self.processing_stats["start_time"]
        avg_processing_time = (
            self.processing_stats["processing_time_total"] /
            max(self.processing_stats["ticks_processed"], 1)
        ) * 1000  # Convert to ms

        return {
            "ticks_processed": self.processing_stats["ticks_processed"],
            "candles_generated": self.processing_stats["candles_generated"],
            "alerts_sent": self.processing_stats["alerts_sent"],
            "uptime_seconds": uptime,
            "ticks_per_second": self.processing_stats["ticks_processed"] / max(uptime, 1),
            "average_processing_time_ms": avg_processing_time,
            "total_processing_time_seconds": self.processing_stats["processing_time_total"]
        }