"""
Simplified SuperNova AI Enhanced Service
Avoids problematic dependencies while maintaining core functionality
"""

import os
import asyncio
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import requests
import pandas as pd

# Core AI Libraries (only if available)
try:
    from langchain_core.messages import HumanMessage, SystemMessage
    from langchain_anthropic import ChatAnthropic
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    logging.warning("LangChain not available - using simplified mode")

# Vector Database (only if available)
try:
    import chromadb
    CHROMADB_AVAILABLE = True
except ImportError:
    CHROMADB_AVAILABLE = False
    logging.warning("ChromaDB not available - RAG features disabled")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimpleEnhancedAI:
    """Simplified enhanced AI service without problematic dependencies"""

    def __init__(self):
        # Initialize Claude if available
        claude_api_key = os.getenv("CLAUDE_API_KEY")
        if claude_api_key and LANGCHAIN_AVAILABLE:
            try:
                self.claude = ChatAnthropic(
                    model="claude-3-5-sonnet-20241022",
                    api_key=claude_api_key,
                    temperature=0.1,
                    max_tokens=4000
                )
                logger.info("Claude AI initialized successfully")
            except Exception as e:
                logger.warning(f"Claude initialization failed: {e}")
                self.claude = None
        else:
            self.claude = None
            logger.warning("Claude AI not available - using basic analysis")

        # Initialize vector database if available
        if CHROMADB_AVAILABLE:
            try:
                self.chroma_client = chromadb.Client()
                logger.info("ChromaDB initialized successfully")
            except Exception as e:
                logger.warning(f"ChromaDB initialization failed: {e}")
                self.chroma_client = None
        else:
            self.chroma_client = None

        self.documents = []  # Simple in-memory document store

        logger.info("Simple Enhanced AI initialized")

    def get_market_data(self, symbol: str) -> Dict[str, Any]:
        """Get basic market data without yfinance"""
        try:
            # Use a simple API or return mock data
            # For demo purposes, return realistic mock data
            import random
            base_price = {"AAPL": 230, "MSFT": 350, "GOOGL": 140, "AMZN": 150, "TSLA": 250}

            current_price = base_price.get(symbol, 100) + random.uniform(-5, 5)
            volume = random.randint(1000000, 50000000)

            return {
                "symbol": symbol,
                "current_price": round(current_price, 2),
                "volume": volume,
                "high": round(current_price * 1.02, 2),
                "low": round(current_price * 0.98, 2),
                "timestamp": datetime.now().isoformat(),
                "source": "mock_data"
            }
        except Exception as e:
            logger.error(f"Error getting market data: {e}")
            return {"error": str(e), "symbol": symbol}

    async def call_claude(self, system_prompt: str, user_prompt: str) -> str:
        """Call Claude AI if available"""
        if self.claude:
            try:
                response = await self.claude.ainvoke([
                    SystemMessage(content=system_prompt),
                    HumanMessage(content=user_prompt)
                ])
                return response.content
            except Exception as e:
                logger.error(f"Claude API error: {e}")
                return f"Claude temporarily unavailable: {str(e)}"
        else:
            return "Enhanced AI analysis requires Claude API key. Basic analysis provided instead."

    def generate_technical_analysis(self, market_data: Dict[str, Any]) -> str:
        """Generate basic technical analysis"""
        if "error" in market_data:
            return f"Unable to analyze due to data error: {market_data['error']}"

        current_price = market_data.get("current_price", 0)
        volume = market_data.get("volume", 0)
        high = market_data.get("high", 0)
        low = market_data.get("low", 0)

        volatility = ((high - low) / current_price * 100) if current_price > 0 else 0

        analysis = f"""
        Technical Analysis for {market_data.get('symbol', 'Unknown')}:

        Current Price: ${current_price:.2f}
        Session High: ${high:.2f}
        Session Low: ${low:.2f}
        Volume: {volume:,}
        Volatility: {volatility:.2f}%

        Key Levels:
        - Support: ${low:.2f}
        - Resistance: ${high:.2f}
        - Average: ${(high + low) / 2:.2f}

        Risk Assessment: {'Low' if volatility < 3 else 'Medium' if volatility < 6 else 'High'}
        """

        return analysis.strip()

    def generate_fundamental_analysis(self, symbol: str, market_data: Dict[str, Any]) -> str:
        """Generate basic fundamental analysis"""
        # Mock fundamental data for demo
        fundamentals = {
            "AAPL": {"pe": 28.5, "sector": "Technology", "market_cap": "3.5T"},
            "MSFT": {"pe": 32.1, "sector": "Technology", "market_cap": "2.8T"},
            "GOOGL": {"pe": 24.7, "sector": "Technology", "market_cap": "1.7T"},
            "AMZN": {"pe": 45.2, "sector": "Consumer Discretionary", "market_cap": "1.5T"},
            "TSLA": {"pe": 65.8, "sector": "Automotive", "market_cap": "800B"}
        }

        data = fundamentals.get(symbol, {"pe": "N/A", "sector": "Unknown", "market_cap": "N/A"})

        analysis = f"""
        Fundamental Analysis for {symbol}:

        Valuation Metrics:
        - P/E Ratio: {data['pe']}
        - Market Cap: {data['market_cap']}
        - Sector: {data['sector']}

        Current Price: ${market_data.get('current_price', 0):.2f}

        Investment Grade: {'Strong Buy' if isinstance(data['pe'], float) and data['pe'] < 30 else 'Hold'}
        """

        return analysis.strip()

    def add_document(self, document: str, metadata: Dict[str, Any] = None):
        """Add document to simple storage"""
        doc_entry = {
            "content": document,
            "metadata": metadata or {},
            "timestamp": datetime.now().isoformat(),
            "id": len(self.documents)
        }
        self.documents.append(doc_entry)
        logger.info(f"Added document {doc_entry['id']} to knowledge base")

    def search_documents(self, query: str, limit: int = 5) -> List[str]:
        """Simple document search"""
        # Basic keyword search
        results = []
        query_words = query.lower().split()

        for doc in self.documents:
            content_lower = doc["content"].lower()
            score = sum(1 for word in query_words if word in content_lower)
            if score > 0:
                results.append((score, doc["content"]))

        # Sort by relevance and return top results
        results.sort(key=lambda x: x[0], reverse=True)
        return [content for _, content in results[:limit]]

    async def enhanced_analysis(self, query: str, symbol: str, portfolio_value: float = 10000.0) -> Dict[str, Any]:
        """Main enhanced analysis function"""
        try:
            # Get market data
            market_data = self.get_market_data(symbol)

            # Generate technical analysis
            technical_analysis = self.generate_technical_analysis(market_data)

            # Generate fundamental analysis
            fundamental_analysis = self.generate_fundamental_analysis(symbol, market_data)

            # Search relevant documents
            relevant_docs = self.search_documents(f"{query} {symbol}")

            # Enhanced analysis with Claude if available
            if self.claude:
                enhanced_prompt = f"""
                Provide comprehensive investment analysis for {symbol}.

                Query: {query}
                Portfolio Value: ${portfolio_value:,.2f}

                Technical Analysis: {technical_analysis}
                Fundamental Analysis: {fundamental_analysis}
                Relevant Research: {' '.join(relevant_docs[:2])}

                Provide:
                1. Investment recommendation (Buy/Hold/Sell)
                2. Price target
                3. Risk assessment
                4. Position sizing for the portfolio
                5. Key catalysts and risks
                """

                enhanced_content = await self.call_claude(
                    "You are a senior investment analyst with 20+ years experience.",
                    enhanced_prompt
                )
            else:
                enhanced_content = f"""
                Basic Analysis for {symbol}:

                Based on current data:
                - Price: ${market_data.get('current_price', 0):.2f}
                - Recommendation: Hold (requires Claude API for detailed analysis)
                - Risk Level: Medium
                - Suggested allocation: 5-10% of portfolio

                For enhanced analysis, please set CLAUDE_API_KEY environment variable.
                """

            # Calculate confidence score
            confidence = 0.8 if self.claude else 0.4

            return {
                "analysis": enhanced_content,
                "technical_analysis": technical_analysis,
                "fundamental_analysis": fundamental_analysis,
                "market_data": market_data,
                "relevant_documents": relevant_docs,
                "confidence_score": confidence,
                "timestamp": datetime.now().isoformat(),
                "symbol": symbol,
                "query": query
            }

        except Exception as e:
            logger.error(f"Enhanced analysis error: {e}")
            return {
                "analysis": f"Analysis error: {str(e)}",
                "error": str(e),
                "confidence_score": 0.0,
                "timestamp": datetime.now().isoformat()
            }

# Global instance
simple_enhanced_ai = SimpleEnhancedAI()

# Initialize with sample documents
def initialize_sample_data():
    """Initialize with sample financial data"""
    sample_docs = [
        "Federal Reserve maintains interest rates, supporting equity markets and growth stocks.",
        "Technology sector shows strong fundamentals with cloud computing and AI adoption driving growth.",
        "Apple reports strong iPhone sales and services revenue growth in latest earnings.",
        "Microsoft Azure cloud revenue up 30% year-over-year, driving strong financial results.",
        "Tesla delivery numbers exceed expectations, boosting investor confidence in EV market."
    ]

    for doc in sample_docs:
        simple_enhanced_ai.add_document(doc, {"type": "market_insight"})

    logger.info("Sample financial data initialized")

if __name__ == "__main__":
    # Test the simple enhanced AI
    async def test():
        initialize_sample_data()

        result = await simple_enhanced_ai.enhanced_analysis(
            "Should I buy Apple stock for long-term growth?",
            "AAPL",
            50000.0
        )

        print("Enhanced Analysis Result:")
        print(f"Confidence: {result['confidence_score']}")
        print(f"Analysis: {result['analysis'][:500]}...")

    asyncio.run(test())