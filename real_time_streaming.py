"""
SuperNova AI Real-Time Streaming Service
Implements Kafka-based real-time data processing for financial streams
"""

import os
import asyncio
import json
import logging
from typing import Dict, List, Any, Optional, Callable
from datetime import datetime, timedelta
import threading
from concurrent.futures import ThreadPoolExecutor

# Kafka and Redis
from kafka import KafkaProducer, KafkaConsumer
from kafka.errors import KafkaError
import redis

# Celery for background tasks
from celery import Celery

# Financial data
import yfinance as yf
import websocket
import requests
from alpha_vantage.timeseries import TimeSeries

# Import existing services
from enhanced_ai_service import enhanced_ai_service
from rag_document_processor import rag_processor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RealTimeStreamingService:
    """Real-time financial data streaming with Kafka and Redis"""

    def __init__(self):
        # Kafka configuration
        self.kafka_bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
        self.kafka_producer = None
        self.kafka_consumers = {}

        # Redis configuration
        self.redis_host = os.getenv("REDIS_HOST", "localhost")
        self.redis_port = int(os.getenv("REDIS_PORT", 6379))
        self.redis_client = None

        # Celery configuration
        self.celery_app = Celery(
            'supernova_streaming',
            broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"),
            backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
        )

        # WebSocket connections
        self.websocket_connections = {}

        # Data streams
        self.active_streams = {
            "market_data": False,
            "news_feed": False,
            "options_flow": False,
            "economic_indicators": False
        }

        # Subscribers
        self.stream_subscribers = {}

        # Alpha Vantage API
        self.alpha_vantage_key = os.getenv("ALPHA_VANTAGE_KEY")
        if self.alpha_vantage_key:
            self.alpha_vantage = TimeSeries(key=self.alpha_vantage_key, output_format='pandas')

        logger.info("Real-Time Streaming Service initialized")

    async def initialize(self):
        """Initialize Kafka, Redis, and other connections"""
        try:
            # Initialize Kafka producer
            self.kafka_producer = KafkaProducer(
                bootstrap_servers=self.kafka_bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=lambda k: str(k).encode('utf-8') if k else None
            )

            # Initialize Redis client
            self.redis_client = redis.Redis(
                host=self.redis_host,
                port=self.redis_port,
                decode_responses=True
            )

            # Test connections
            await self._test_connections()

            logger.info("Streaming service initialized successfully")

        except Exception as e:
            logger.error(f"Failed to initialize streaming service: {e}")
            raise

    async def _test_connections(self):
        """Test Kafka and Redis connections"""
        try:
            # Test Redis
            self.redis_client.ping()
            logger.info("Redis connection successful")

            # Test Kafka (send test message)
            test_message = {"test": "connection", "timestamp": datetime.now().isoformat()}
            future = self.kafka_producer.send('test_topic', test_message)
            future.get(timeout=10)
            logger.info("Kafka connection successful")

        except Exception as e:
            logger.warning(f"Connection test warning: {e}")

    async def start_market_data_stream(self, symbols: List[str]):
        """Start real-time market data streaming for given symbols"""
        try:
            self.active_streams["market_data"] = True

            # Create Kafka topic for market data
            topic_name = "market_data_stream"

            # Start background task for each symbol
            for symbol in symbols:
                threading.Thread(
                    target=self._stream_market_data_worker,
                    args=(symbol, topic_name),
                    daemon=True
                ).start()

            logger.info(f"Started market data streaming for {len(symbols)} symbols")

        except Exception as e:
            logger.error(f"Failed to start market data stream: {e}")

    def _stream_market_data_worker(self, symbol: str, topic_name: str):
        """Worker thread for streaming market data"""
        try:
            while self.active_streams["market_data"]:
                # Get current market data (simulated real-time for demo)
                ticker = yf.Ticker(symbol)
                data = ticker.history(period="1d", interval="1m").tail(1)

                if not data.empty:
                    market_data = {
                        "symbol": symbol,
                        "timestamp": datetime.now().isoformat(),
                        "price": float(data['Close'].iloc[0]),
                        "volume": int(data['Volume'].iloc[0]),
                        "high": float(data['High'].iloc[0]),
                        "low": float(data['Low'].iloc[0]),
                        "open": float(data['Open'].iloc[0])
                    }

                    # Send to Kafka
                    self.kafka_producer.send(topic_name, key=symbol, value=market_data)

                    # Cache in Redis with expiration
                    self.redis_client.setex(
                        f"market_data:{symbol}",
                        60,  # 1 minute expiration
                        json.dumps(market_data)
                    )

                    # Trigger real-time analysis if significant price movement
                    asyncio.create_task(self._check_price_alerts(symbol, market_data))

                # Wait before next update (in production, this would be real WebSocket data)
                asyncio.sleep(10)

        except Exception as e:
            logger.error(f"Market data worker error for {symbol}: {e}")

    async def _check_price_alerts(self, symbol: str, market_data: Dict[str, Any]):
        """Check for significant price movements and trigger alerts"""
        try:
            # Get previous price from Redis
            prev_data_json = self.redis_client.get(f"market_data:{symbol}:prev")
            if prev_data_json:
                prev_data = json.loads(prev_data_json)
                price_change = (market_data["price"] - prev_data["price"]) / prev_data["price"]

                # If price movement > 2%, trigger analysis
                if abs(price_change) > 0.02:
                    alert_data = {
                        "symbol": symbol,
                        "alert_type": "significant_price_movement",
                        "price_change": price_change,
                        "current_price": market_data["price"],
                        "previous_price": prev_data["price"],
                        "timestamp": datetime.now().isoformat()
                    }

                    # Send alert to Kafka
                    self.kafka_producer.send("price_alerts", key=symbol, value=alert_data)

                    # Trigger AI analysis
                    await self._trigger_ai_analysis(symbol, alert_data)

            # Store current data as previous
            self.redis_client.setex(
                f"market_data:{symbol}:prev",
                3600,  # 1 hour expiration
                json.dumps(market_data)
            )

        except Exception as e:
            logger.error(f"Price alert check error: {e}")

    async def _trigger_ai_analysis(self, symbol: str, alert_data: Dict[str, Any]):
        """Trigger AI analysis for significant market events"""
        try:
            query = f"Analyze the {alert_data['price_change']:.2%} price movement in {symbol}"

            # Queue AI analysis task
            self.celery_app.send_task(
                'analyze_market_event',
                args=[symbol, query, alert_data],
                queue='ai_analysis'
            )

            logger.info(f"Triggered AI analysis for {symbol} price movement")

        except Exception as e:
            logger.error(f"Failed to trigger AI analysis: {e}")

    async def start_news_feed_stream(self):
        """Start real-time financial news streaming"""
        try:
            self.active_streams["news_feed"] = True

            # Start background task for news monitoring
            threading.Thread(
                target=self._stream_news_worker,
                daemon=True
            ).start()

            logger.info("Started news feed streaming")

        except Exception as e:
            logger.error(f"Failed to start news feed stream: {e}")

    def _stream_news_worker(self):
        """Worker thread for streaming financial news"""
        try:
            while self.active_streams["news_feed"]:
                # Process latest financial news (simplified for demo)
                news_count = asyncio.run(rag_processor.ingest_financial_news(5))

                if news_count > 0:
                    news_event = {
                        "event_type": "news_batch_processed",
                        "articles_count": news_count,
                        "timestamp": datetime.now().isoformat()
                    }

                    # Send to Kafka
                    self.kafka_producer.send("news_stream", value=news_event)

                # Wait before next batch
                asyncio.sleep(300)  # 5 minutes

        except Exception as e:
            logger.error(f"News stream worker error: {e}")

    async def start_options_flow_stream(self, symbols: List[str]):
        """Start options flow monitoring (placeholder for premium data)"""
        try:
            self.active_streams["options_flow"] = True

            # Simulated options flow data (replace with real options data provider)
            threading.Thread(
                target=self._stream_options_worker,
                args=(symbols,),
                daemon=True
            ).start()

            logger.info(f"Started options flow streaming for {len(symbols)} symbols")

        except Exception as e:
            logger.error(f"Failed to start options flow stream: {e}")

    def _stream_options_worker(self, symbols: List[str]):
        """Worker thread for options flow data"""
        try:
            while self.active_streams["options_flow"]:
                for symbol in symbols:
                    # Simulated options flow data
                    options_data = {
                        "symbol": symbol,
                        "timestamp": datetime.now().isoformat(),
                        "unusual_activity": False,  # Placeholder
                        "call_put_ratio": 1.2,     # Placeholder
                        "implied_volatility": 0.25,  # Placeholder
                        "large_trades": []           # Placeholder
                    }

                    # Send to Kafka
                    self.kafka_producer.send("options_flow", key=symbol, value=options_data)

                # Wait before next update
                asyncio.sleep(60)  # 1 minute

        except Exception as e:
            logger.error(f"Options flow worker error: {e}")

    async def subscribe_to_stream(self, topic: str, callback: Callable):
        """Subscribe to a Kafka stream with callback"""
        try:
            if topic not in self.kafka_consumers:
                consumer = KafkaConsumer(
                    topic,
                    bootstrap_servers=self.kafka_bootstrap_servers,
                    value_deserializer=lambda m: json.loads(m.decode('utf-8')),
                    group_id=f"supernova_{topic}_group"
                )
                self.kafka_consumers[topic] = consumer

                # Start consumer in background thread
                threading.Thread(
                    target=self._consumer_worker,
                    args=(topic, callback),
                    daemon=True
                ).start()

            logger.info(f"Subscribed to {topic} stream")

        except Exception as e:
            logger.error(f"Failed to subscribe to {topic}: {e}")

    def _consumer_worker(self, topic: str, callback: Callable):
        """Worker thread for Kafka consumer"""
        try:
            consumer = self.kafka_consumers[topic]
            for message in consumer:
                try:
                    callback(message.value)
                except Exception as e:
                    logger.error(f"Callback error for {topic}: {e}")

        except Exception as e:
            logger.error(f"Consumer worker error for {topic}: {e}")

    async def get_real_time_data(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get latest real-time data from Redis cache"""
        try:
            data_json = self.redis_client.get(f"market_data:{symbol}")
            if data_json:
                return json.loads(data_json)
            return None

        except Exception as e:
            logger.error(f"Failed to get real-time data for {symbol}: {e}")
            return None

    async def stop_all_streams(self):
        """Stop all active streams"""
        try:
            for stream_type in self.active_streams:
                self.active_streams[stream_type] = False

            # Close Kafka connections
            if self.kafka_producer:
                self.kafka_producer.close()

            for consumer in self.kafka_consumers.values():
                consumer.close()

            logger.info("All streams stopped")

        except Exception as e:
            logger.error(f"Error stopping streams: {e}")

# Celery tasks
@enhanced_ai_service.celery_app.task(name='analyze_market_event')
def analyze_market_event(symbol: str, query: str, alert_data: Dict[str, Any]):
    """Celery task for AI analysis of market events"""
    try:
        # Run AI analysis (simplified for demo)
        analysis_result = asyncio.run(
            enhanced_ai_service.enhanced_ai_analysis(
                query=query,
                symbol=symbol,
                analysis_type="event_driven",
                portfolio_value=10000.0
            )
        )

        # Store result in Redis
        result_key = f"analysis_result:{symbol}:{datetime.now().timestamp()}"
        enhanced_ai_service.redis_client.setex(
            result_key,
            3600,  # 1 hour expiration
            json.dumps(analysis_result)
        )

        logger.info(f"Completed AI analysis for {symbol} market event")
        return analysis_result

    except Exception as e:
        logger.error(f"AI analysis task error: {e}")
        return {"error": str(e)}

# Global instance
streaming_service = RealTimeStreamingService()

# Example usage functions
async def setup_default_streams():
    """Set up default streaming configuration"""
    try:
        await streaming_service.initialize()

        # Start market data streams for major symbols
        major_symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "BRK-B"]
        await streaming_service.start_market_data_stream(major_symbols)

        # Start news feed
        await streaming_service.start_news_feed_stream()

        # Start options flow monitoring
        await streaming_service.start_options_flow_stream(major_symbols[:4])

        logger.info("Default streaming setup complete")

    except Exception as e:
        logger.error(f"Failed to setup default streams: {e}")

async def setup_stream_callbacks():
    """Set up callback functions for stream processing"""

    def market_data_callback(data):
        """Handle real-time market data"""
        print(f"Market Data: {data['symbol']} - ${data['price']:.2f}")

    def price_alert_callback(data):
        """Handle price alerts"""
        print(f"Price Alert: {data['symbol']} moved {data['price_change']:.2%}")

    def news_callback(data):
        """Handle news updates"""
        print(f"News Update: {data['articles_count']} new articles processed")

    # Subscribe to streams
    await streaming_service.subscribe_to_stream("market_data_stream", market_data_callback)
    await streaming_service.subscribe_to_stream("price_alerts", price_alert_callback)
    await streaming_service.subscribe_to_stream("news_stream", news_callback)

if __name__ == "__main__":
    # Test the streaming service
    async def test_streaming():
        await setup_default_streams()
        await setup_stream_callbacks()

        # Keep running for demo
        await asyncio.sleep(60)
        await streaming_service.stop_all_streams()

    asyncio.run(test_streaming())