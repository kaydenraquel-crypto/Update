"""
Advanced News & Sentiment Analysis Service
==========================================

Real-time news aggregation and sentiment analysis for trading decisions:
- Multi-source news aggregation
- AI-powered sentiment analysis
- Social media sentiment tracking
- Market impact assessment
- Real-time alerts and notifications
"""

import asyncio
import aiohttp
import logging
import os
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
import feedparser
import re
from textblob import TextBlob
# Optional: finance-specific sentiment via FinBERT
try:
    from transformers import pipeline as hf_pipeline
except Exception:
    hf_pipeline = None
import yfinance as yf

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SentimentAnalyzer")

@dataclass
class NewsArticle:
    """News article data structure"""
    title: str
    content: str
    source: str
    url: str
    published_at: datetime
    author: Optional[str] = None
    sentiment_score: float = 0.0  # -1 to 1
    sentiment_label: str = "neutral"
    relevance_score: float = 0.0  # 0 to 1
    symbols_mentioned: List[str] = None
    keywords: List[str] = None
    impact_score: float = 0.0  # 0 to 1

    def __post_init__(self):
        if self.symbols_mentioned is None:
            self.symbols_mentioned = []
        if self.keywords is None:
            self.keywords = []

@dataclass
class SentimentData:
    """Aggregated sentiment data for a symbol"""
    symbol: str
    overall_sentiment: float  # -1 to 1
    sentiment_label: str
    confidence: float
    article_count: int
    positive_articles: int
    negative_articles: int
    neutral_articles: int
    trending_keywords: List[str]
    impact_score: float
    timestamp: datetime
    sources: List[str]

@dataclass
class MarketAlert:
    """Market alert based on sentiment analysis"""
    alert_type: str  # "sentiment_spike", "news_break", "social_buzz"
    symbol: str
    title: str
    description: str
    sentiment_change: float
    confidence: float
    urgency: str  # "low", "medium", "high"
    timestamp: datetime
    related_articles: List[str]

class NewsSource:
    """Base class for news sources"""

    def __init__(self, name: str, base_url: str):
        self.name = name
        self.base_url = base_url
        self.rate_limit = 1.0  # seconds between requests
        self.last_request = 0

    async def fetch_news(self, symbol: str = None, limit: int = 10) -> List[NewsArticle]:
        """Fetch news articles from this source"""
        raise NotImplementedError

    async def _rate_limited_request(self, url: str, session: aiohttp.ClientSession) -> Dict:
        """Make rate-limited HTTP request"""
        # Respect rate limit
        time_since_last = time.time() - self.last_request
        if time_since_last < self.rate_limit:
            await asyncio.sleep(self.rate_limit - time_since_last)

        try:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                self.last_request = time.time()
                if response.status == 200:
                    return await response.json()
                else:
                    logger.warning(f"{self.name}: HTTP {response.status} for {url}")
                    return {}
        except Exception as e:
            logger.error(f"{self.name}: Request failed for {url}: {e}")
            return {}

class CryptoNewsSource(NewsSource):
    """Cryptocurrency news aggregator"""

    def __init__(self):
        super().__init__("CryptoPanic", "https://cryptopanic.com/api/v1/")
        self.api_key = os.getenv('CRYPTOPANIC_API_KEY', '')

    async def fetch_news(self, symbol: str = None, limit: int = 10) -> List[NewsArticle]:
        articles = []

        try:
            # Use RSS feeds as fallback if no API key
            rss_feeds = [
                "https://cointelegraph.com/rss",
                "https://decrypt.co/feed",
                "https://cryptonews.com/news/feed/",
                "https://coindesk.com/arc/outboundfeeds/rss/"
            ]

            async with aiohttp.ClientSession() as session:
                for feed_url in rss_feeds[:2]:  # Limit to 2 feeds for performance
                    try:
                        async with session.get(feed_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                            if response.status == 200:
                                content = await response.text()
                                feed = feedparser.parse(content)

                                for entry in feed.entries[:limit//2]:  # Split limit between feeds
                                    article = NewsArticle(
                                        title=entry.title,
                                        content=entry.get('summary', entry.get('description', '')),
                                        source=feed.feed.title,
                                        url=entry.link,
                                        published_at=self._parse_date(entry.get('published', '')),
                                        author=entry.get('author', '')
                                    )
                                    articles.append(article)

                    except Exception as e:
                        logger.error(f"Failed to fetch from {feed_url}: {e}")

        except Exception as e:
            logger.error(f"CryptoNewsSource error: {e}")

        return articles[:limit]

    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime"""
        try:
            import dateutil.parser
            return dateutil.parser.parse(date_str)
        except:
            return datetime.now()

class FinancialNewsSource(NewsSource):
    """Financial news aggregator"""

    def __init__(self):
        super().__init__("Financial News", "https://api.marketaux.com/v1/")
        self.api_key = os.getenv('MARKETAUX_API_KEY', '')

    async def fetch_news(self, symbol: str = None, limit: int = 10) -> List[NewsArticle]:
        articles = []

        try:
            # Use RSS feeds as primary source
            rss_feeds = [
                "https://feeds.bloomberg.com/markets/news.rss",
                "https://www.reuters.com/business/finance/rss",
                "https://finance.yahoo.com/news/rssindex",
                "https://www.cnbc.com/id/100003114/device/rss/rss.html"
            ]

            async with aiohttp.ClientSession() as session:
                for feed_url in rss_feeds[:2]:  # Limit for performance
                    try:
                        async with session.get(feed_url, timeout=aiohttp.ClientTimeout(total=10)) as response:
                            if response.status == 200:
                                content = await response.text()
                                feed = feedparser.parse(content)

                                for entry in feed.entries[:limit//2]:
                                    # Filter by symbol if specified
                                    if symbol and symbol.upper() not in entry.title.upper() and symbol.upper() not in entry.get('summary', '').upper():
                                        continue

                                    article = NewsArticle(
                                        title=entry.title,
                                        content=entry.get('summary', entry.get('description', '')),
                                        source=feed.feed.title,
                                        url=entry.link,
                                        published_at=self._parse_date(entry.get('published', '')),
                                        author=entry.get('author', '')
                                    )
                                    articles.append(article)

                    except Exception as e:
                        logger.error(f"Failed to fetch from {feed_url}: {e}")

        except Exception as e:
            logger.error(f"FinancialNewsSource error: {e}")

        return articles[:limit]

    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string to datetime"""
        try:
            import dateutil.parser
            return dateutil.parser.parse(date_str)
        except:
            return datetime.now()

class SentimentAnalyzer:
    """Advanced sentiment analysis engine"""

    def __init__(self):
        self.news_sources = [
            CryptoNewsSource(),
            FinancialNewsSource()
        ]

        # Trading-specific sentiment keywords
        self.bullish_keywords = [
            'rally', 'surge', 'moon', 'bullish', 'pump', 'breakout', 'explosion',
            'rocket', 'gains', 'profit', 'bull', 'rise', 'soar', 'spike', 'jump'
        ]

        self.bearish_keywords = [
            'crash', 'dump', 'bearish', 'decline', 'fall', 'drop', 'plunge',
            'collapse', 'bear', 'correction', 'sell-off', 'panic', 'fear', 'loss'
        ]

        # Cache for processed articles
        self.article_cache = {}
        self.sentiment_cache = {}

        # Initialize FinBERT pipeline if available
        self._finbert = None
        if hf_pipeline is not None:
            try:
                model_name = os.getenv("SUPERNOVA_FINBERT_MODEL", "yiyanghkust/finbert-tone")
                # Limit max length implicitly by slicing input text later
                self._finbert = hf_pipeline(
                    task="text-classification",
                    model=model_name,
                    truncation=True
                )
                logger.info(f"FinBERT sentiment model loaded: {model_name}")
            except Exception as e:
                logger.warning(f"FinBERT unavailable, falling back to TextBlob: {e}")

    async def analyze_symbol_sentiment(self, symbol: str, hours_back: int = 24) -> SentimentData:
        """Analyze sentiment for a specific symbol"""
        try:
            logger.info(f"Analyzing sentiment for {symbol}")

            # Fetch news from all sources
            all_articles = []
            for source in self.news_sources:
                try:
                    articles = await source.fetch_news(symbol, limit=20)
                    all_articles.extend(articles)
                except Exception as e:
                    logger.error(f"Failed to fetch from {source.name}: {e}")

            # Filter recent articles
            cutoff_time = datetime.now() - timedelta(hours=hours_back)
            recent_articles = [a for a in all_articles if a.published_at > cutoff_time]

            if not recent_articles:
                # Return neutral sentiment if no articles
                return SentimentData(
                    symbol=symbol,
                    overall_sentiment=0.0,
                    sentiment_label="neutral",
                    confidence=0.0,
                    article_count=0,
                    positive_articles=0,
                    negative_articles=0,
                    neutral_articles=0,
                    trending_keywords=[],
                    impact_score=0.0,
                    timestamp=datetime.now(),
                    sources=[]
                )

            # Analyze sentiment for each article
            analyzed_articles = []
            for article in recent_articles:
                analyzed = await self._analyze_article_sentiment(article, symbol)
                if analyzed:
                    analyzed_articles.append(analyzed)

            # Aggregate sentiment
            sentiment_data = self._aggregate_sentiment(symbol, analyzed_articles)

            # Cache results
            cache_key = f"{symbol}_{hours_back}h"
            self.sentiment_cache[cache_key] = {
                'data': sentiment_data,
                'timestamp': datetime.now()
            }

            return sentiment_data

        except Exception as e:
            logger.error(f"Sentiment analysis failed for {symbol}: {e}")
            # Return neutral sentiment on error
            return SentimentData(
                symbol=symbol,
                overall_sentiment=0.0,
                sentiment_label="neutral",
                confidence=0.0,
                article_count=0,
                positive_articles=0,
                negative_articles=0,
                neutral_articles=0,
                trending_keywords=[],
                impact_score=0.0,
                timestamp=datetime.now(),
                sources=[]
            )

    async def _analyze_article_sentiment(self, article: NewsArticle, symbol: str) -> Optional[NewsArticle]:
        """Analyze sentiment of a single article"""
        try:
            # Check relevance to symbol
            full_text = f"{article.title} {article.content}"
            symbol_mentions = len(re.findall(rf'\b{re.escape(symbol)}\b', full_text, re.IGNORECASE))

            if symbol_mentions == 0:
                return None  # Not relevant

            article.relevance_score = min(1.0, symbol_mentions / 10)  # Scale relevance

            # Prefer FinBERT for finance-specific sentiment
            sentiment_score = 0.0
            if self._finbert is not None:
                try:
                    # Limit input length to control inference time
                    sample_text = full_text[:2000]
                    res = self._finbert(sample_text)
                    # Transformers pipelines sometimes return list[dict]
                    pred = res[0] if isinstance(res, list) else res
                    label = str(pred.get("label", "neutral")).lower()
                    score = float(pred.get("score", 0.5))
                    if "pos" in label:
                        sentiment_score = score  # 0..1
                    elif "neg" in label:
                        sentiment_score = -score
                    else:
                        sentiment_score = 0.0
                except Exception as e:
                    logger.warning(f"FinBERT inference failed, using TextBlob: {e}")
                    blob = TextBlob(full_text)
                    sentiment_score = blob.sentiment.polarity
            else:
                # Fallback: TextBlob
                blob = TextBlob(full_text)
                sentiment_score = blob.sentiment.polarity  # -1 to 1

            # Enhance with trading-specific keywords
            trading_sentiment = self._analyze_trading_sentiment(full_text)

            # Combine sentiment scores
            article.sentiment_score = (sentiment_score + trading_sentiment) / 2

            # Classify sentiment
            if article.sentiment_score > 0.1:
                article.sentiment_label = "positive"
            elif article.sentiment_score < -0.1:
                article.sentiment_label = "negative"
            else:
                article.sentiment_label = "neutral"

            # Extract keywords
            article.keywords = self._extract_keywords(full_text)
            article.symbols_mentioned = [symbol]

            # Calculate impact score based on source credibility and recency
            source_weight = self._get_source_weight(article.source)
            time_weight = self._get_time_weight(article.published_at)
            article.impact_score = article.relevance_score * source_weight * time_weight

            return article

        except Exception as e:
            logger.error(f"Failed to analyze article sentiment: {e}")
            return None

    def _analyze_trading_sentiment(self, text: str) -> float:
        """Analyze trading-specific sentiment"""
        text_lower = text.lower()

        bullish_count = sum(1 for keyword in self.bullish_keywords if keyword in text_lower)
        bearish_count = sum(1 for keyword in self.bearish_keywords if keyword in text_lower)

        total_keywords = bullish_count + bearish_count
        if total_keywords == 0:
            return 0.0

        return (bullish_count - bearish_count) / total_keywords

    def _extract_keywords(self, text: str) -> List[str]:
        """Extract relevant keywords from text"""
        # Simple keyword extraction (could be enhanced with NLP libraries)
        words = re.findall(r'\b\w+\b', text.lower())

        # Filter relevant trading/crypto keywords
        relevant_keywords = []
        trading_terms = [
            'bitcoin', 'ethereum', 'crypto', 'blockchain', 'defi', 'nft',
            'trading', 'market', 'price', 'volume', 'bullish', 'bearish',
            'rally', 'correction', 'support', 'resistance', 'breakout'
        ]

        for word in words:
            if word in trading_terms or len(word) > 6:  # Longer words might be relevant
                relevant_keywords.append(word)

        # Return top keywords
        from collections import Counter
        keyword_counts = Counter(relevant_keywords)
        return [keyword for keyword, count in keyword_counts.most_common(10)]

    def _get_source_weight(self, source: str) -> float:
        """Get credibility weight for news source"""
        source_weights = {
            'Bloomberg': 1.0,
            'Reuters': 0.9,
            'CoinDesk': 0.8,
            'Cointelegraph': 0.7,
            'Yahoo Finance': 0.6,
            'CNBC': 0.8,
            'MarketWatch': 0.6
        }

        for known_source, weight in source_weights.items():
            if known_source.lower() in source.lower():
                return weight

        return 0.5  # Default weight for unknown sources

    def _get_time_weight(self, published_at: datetime) -> float:
        """Get time-based weight (more recent = higher weight)"""
        hours_ago = (datetime.now() - published_at).total_seconds() / 3600

        if hours_ago < 1:
            return 1.0
        elif hours_ago < 6:
            return 0.8
        elif hours_ago < 24:
            return 0.6
        else:
            return 0.3

    def _aggregate_sentiment(self, symbol: str, articles: List[NewsArticle]) -> SentimentData:
        """Aggregate sentiment from multiple articles"""
        if not articles:
            return SentimentData(
                symbol=symbol,
                overall_sentiment=0.0,
                sentiment_label="neutral",
                confidence=0.0,
                article_count=0,
                positive_articles=0,
                negative_articles=0,
                neutral_articles=0,
                trending_keywords=[],
                impact_score=0.0,
                timestamp=datetime.now(),
                sources=[]
            )

        # Weight sentiments by impact score
        weighted_sentiments = []
        total_weight = 0

        positive_count = 0
        negative_count = 0
        neutral_count = 0

        all_keywords = []
        sources = set()

        for article in articles:
            weight = article.impact_score
            weighted_sentiments.append(article.sentiment_score * weight)
            total_weight += weight

            if article.sentiment_label == "positive":
                positive_count += 1
            elif article.sentiment_label == "negative":
                negative_count += 1
            else:
                neutral_count += 1

            all_keywords.extend(article.keywords)
            sources.add(article.source)

        # Calculate overall sentiment
        overall_sentiment = sum(weighted_sentiments) / total_weight if total_weight > 0 else 0.0

        # Determine sentiment label
        if overall_sentiment > 0.1:
            sentiment_label = "positive"
        elif overall_sentiment < -0.1:
            sentiment_label = "negative"
        else:
            sentiment_label = "neutral"

        # Calculate confidence based on agreement and article count
        agreement = max(positive_count, negative_count, neutral_count) / len(articles)
        article_factor = min(1.0, len(articles) / 10)  # More articles = higher confidence
        confidence = agreement * article_factor

        # Get trending keywords
        from collections import Counter
        keyword_counts = Counter(all_keywords)
        trending_keywords = [keyword for keyword, count in keyword_counts.most_common(5)]

        # Calculate overall impact score
        impact_score = sum(a.impact_score for a in articles) / len(articles) if articles else 0.0

        return SentimentData(
            symbol=symbol,
            overall_sentiment=overall_sentiment,
            sentiment_label=sentiment_label,
            confidence=confidence,
            article_count=len(articles),
            positive_articles=positive_count,
            negative_articles=negative_count,
            neutral_articles=neutral_count,
            trending_keywords=trending_keywords,
            impact_score=impact_score,
            timestamp=datetime.now(),
            sources=list(sources)
        )

    async def detect_sentiment_alerts(self, symbol: str, threshold: float = 0.3) -> List[MarketAlert]:
        """Detect significant sentiment changes that might impact trading"""
        alerts = []

        try:
            # Get current sentiment
            current_sentiment = await self.analyze_symbol_sentiment(symbol, hours_back=1)

            # Get previous sentiment for comparison
            cache_key = f"{symbol}_24h"
            previous_data = self.sentiment_cache.get(cache_key)

            if previous_data and previous_data['timestamp'] > datetime.now() - timedelta(hours=2):
                previous_sentiment = previous_data['data']

                # Check for significant sentiment change
                sentiment_change = current_sentiment.overall_sentiment - previous_sentiment.overall_sentiment

                if abs(sentiment_change) > threshold:
                    alert_type = "sentiment_spike"
                    urgency = "high" if abs(sentiment_change) > 0.5 else "medium"

                    direction = "positive" if sentiment_change > 0 else "negative"

                    alert = MarketAlert(
                        alert_type=alert_type,
                        symbol=symbol,
                        title=f"Significant {direction} sentiment shift detected",
                        description=f"Sentiment changed by {sentiment_change:+.2f} in the last hour. "
                                  f"Based on {current_sentiment.article_count} articles.",
                        sentiment_change=sentiment_change,
                        confidence=current_sentiment.confidence,
                        urgency=urgency,
                        timestamp=datetime.now(),
                        related_articles=[]
                    )

                    alerts.append(alert)

            # Check for high-impact news
            if current_sentiment.impact_score > 0.7 and current_sentiment.article_count >= 3:
                alert = MarketAlert(
                    alert_type="news_break",
                    symbol=symbol,
                    title="High-impact news detected",
                    description=f"Multiple high-credibility sources reporting on {symbol}. "
                              f"Impact score: {current_sentiment.impact_score:.2f}",
                    sentiment_change=0.0,
                    confidence=current_sentiment.confidence,
                    urgency="medium",
                    timestamp=datetime.now(),
                    related_articles=[]
                )

                alerts.append(alert)

        except Exception as e:
            logger.error(f"Failed to detect sentiment alerts for {symbol}: {e}")

        return alerts

    def get_market_sentiment_overview(self, symbols: List[str]) -> Dict[str, Any]:
        """Get sentiment overview for multiple symbols"""
        overview = {
            'timestamp': datetime.now().isoformat(),
            'symbols': {},
            'market_mood': 'neutral',
            'total_articles': 0,
            'trending_keywords': []
        }

        try:
            all_sentiments = []
            all_keywords = []
            total_articles = 0

            for symbol in symbols:
                cache_key = f"{symbol}_24h"
                cached_data = self.sentiment_cache.get(cache_key)

                if cached_data and cached_data['timestamp'] > datetime.now() - timedelta(minutes=30):
                    sentiment_data = cached_data['data']

                    overview['symbols'][symbol] = {
                        'sentiment': sentiment_data.overall_sentiment,
                        'label': sentiment_data.sentiment_label,
                        'confidence': sentiment_data.confidence,
                        'article_count': sentiment_data.article_count
                    }

                    all_sentiments.append(sentiment_data.overall_sentiment)
                    all_keywords.extend(sentiment_data.trending_keywords)
                    total_articles += sentiment_data.article_count

            # Calculate overall market mood
            if all_sentiments:
                avg_sentiment = sum(all_sentiments) / len(all_sentiments)
                if avg_sentiment > 0.1:
                    overview['market_mood'] = 'bullish'
                elif avg_sentiment < -0.1:
                    overview['market_mood'] = 'bearish'
                else:
                    overview['market_mood'] = 'neutral'

            # Get trending keywords across all symbols
            from collections import Counter
            if all_keywords:
                keyword_counts = Counter(all_keywords)
                overview['trending_keywords'] = [keyword for keyword, count in keyword_counts.most_common(10)]

            overview['total_articles'] = total_articles

        except Exception as e:
            logger.error(f"Failed to generate market sentiment overview: {e}")

        return overview

# Global sentiment analyzer instance
sentiment_analyzer = SentimentAnalyzer()

# Async function to get analyzer instance
async def get_sentiment_analyzer() -> SentimentAnalyzer:
    """Get sentiment analyzer instance"""
    return sentiment_analyzer
