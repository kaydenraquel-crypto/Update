"""
SuperNova AI Enhanced Deployment Script
Integrates the enhanced AI system with existing NovaSignal infrastructure
"""

import os
import sys
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

# Import all enhanced services
from enhanced_ai_service import enhanced_ai_service
from rag_document_processor import rag_processor
from real_time_streaming import streaming_service

# Import existing backend (avoiding global instance for now)
# from backend.ai_trading_service import AITradingService

# FastAPI integration
from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Enhanced request models
class EnhancedAnalysisRequest(BaseModel):
    query: str
    symbol: str
    analysis_type: str = "comprehensive"
    portfolio_value: float = 10000.0
    timeframe: str = "1d"
    include_rag: bool = True
    real_time_data: bool = True

class DocumentUploadRequest(BaseModel):
    document_text: str
    document_type: str = "financial_document"
    metadata: Dict[str, Any] = {}

class StreamingConfigRequest(BaseModel):
    symbols: list[str]
    stream_types: list[str] = ["market_data", "news_feed"]

class SuperNovaEnhancedAPI:
    """Enhanced API combining existing NovaSignal with new SuperNova AI features"""

    def __init__(self):
        self.app = FastAPI(
            title="SuperNova AI Enhanced API",
            description="Bloomberg Terminal Killer with Advanced AI",
            version="2.0.0"
        )

        # Initialize base AI service (will implement later for full integration)
        self.base_ai = None

        # Enhanced services
        self.enhanced_ai = enhanced_ai_service
        self.rag_processor = rag_processor
        self.streaming = streaming_service

        # Setup CORS
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],  # Configure appropriately for production
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        self._setup_routes()
        logger.info("SuperNova Enhanced API initialized")

    def _setup_routes(self):
        """Setup all API routes"""

        @self.app.get("/")
        async def root():
            return {
                "message": "SuperNova AI Enhanced API",
                "version": "2.0.0",
                "status": "online",
                "timestamp": datetime.now().isoformat()
            }

        @self.app.get("/health")
        async def health_check():
            """Health check endpoint"""
            try:
                # Check all services
                health_status = {
                    "api": "healthy",
                    "base_ai": "healthy" if self.base_ai else "unavailable",
                    "enhanced_ai": "healthy" if self.enhanced_ai else "unavailable",
                    "rag_system": "healthy" if self.rag_processor else "unavailable",
                    "streaming": "healthy" if self.streaming else "unavailable",
                    "timestamp": datetime.now().isoformat()
                }

                return health_status

            except Exception as e:
                logger.error(f"Health check error: {e}")
                raise HTTPException(status_code=500, detail="Service unhealthy")

        @self.app.post("/ai/analyze/enhanced")
        async def enhanced_ai_analysis(request: EnhancedAnalysisRequest):
            """Enhanced AI analysis endpoint"""
            try:
                # Get real-time data if requested
                real_time_data = None
                if request.real_time_data:
                    real_time_data = await self.streaming.get_real_time_data(request.symbol)

                # Perform enhanced analysis
                result = await self.enhanced_ai.enhanced_ai_analysis(
                    query=request.query,
                    symbol=request.symbol,
                    analysis_type=request.analysis_type,
                    portfolio_value=request.portfolio_value,
                    timeframe=request.timeframe
                )

                # Add real-time data to response
                if real_time_data:
                    result["real_time_data"] = real_time_data

                return result

            except Exception as e:
                logger.error(f"Enhanced AI analysis error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.post("/ai/analyze/basic")
        async def basic_ai_analysis(query: str, symbol: str, timeframe: str = "1d"):
            """Basic AI analysis using simplified implementation"""
            try:
                # Simplified basic analysis for now
                result = {
                    "analysis": f"Basic analysis for {symbol}: {query}",
                    "symbol": symbol,
                    "timeframe": timeframe,
                    "timestamp": datetime.now().isoformat(),
                    "note": "Simplified implementation - full integration coming soon"
                }
                return result

            except Exception as e:
                logger.error(f"Basic AI analysis error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.post("/rag/upload_document")
        async def upload_document(request: DocumentUploadRequest):
            """Upload document to RAG system"""
            try:
                success = await self.rag_processor.enhanced_ai.add_financial_document(
                    request.document_text,
                    {
                        "document_type": request.document_type,
                        "upload_timestamp": datetime.now().isoformat(),
                        **request.metadata
                    }
                )

                return {
                    "status": "success" if success else "failed",
                    "message": "Document uploaded to RAG system",
                    "timestamp": datetime.now().isoformat()
                }

            except Exception as e:
                logger.error(f"Document upload error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.post("/rag/ingest_sec_filing")
        async def ingest_sec_filing(symbol: str, filing_type: str = "10-K"):
            """Ingest SEC filing for a company"""
            try:
                success = await self.rag_processor.ingest_sec_filing(symbol, filing_type)

                return {
                    "status": "success" if success else "failed",
                    "symbol": symbol,
                    "filing_type": filing_type,
                    "timestamp": datetime.now().isoformat()
                }

            except Exception as e:
                logger.error(f"SEC filing ingest error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.post("/streaming/start")
        async def start_streaming(request: StreamingConfigRequest, background_tasks: BackgroundTasks):
            """Start real-time streaming for specified symbols"""
            try:
                # Initialize streaming service
                await self.streaming.initialize()

                # Start requested streams
                if "market_data" in request.stream_types:
                    background_tasks.add_task(
                        self.streaming.start_market_data_stream,
                        request.symbols
                    )

                if "news_feed" in request.stream_types:
                    background_tasks.add_task(self.streaming.start_news_feed_stream)

                if "options_flow" in request.stream_types:
                    background_tasks.add_task(
                        self.streaming.start_options_flow_stream,
                        request.symbols
                    )

                return {
                    "status": "streaming_started",
                    "symbols": request.symbols,
                    "stream_types": request.stream_types,
                    "timestamp": datetime.now().isoformat()
                }

            except Exception as e:
                logger.error(f"Streaming start error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.get("/streaming/data/{symbol}")
        async def get_real_time_data(symbol: str):
            """Get latest real-time data for a symbol"""
            try:
                data = await self.streaming.get_real_time_data(symbol)

                if data is None:
                    raise HTTPException(status_code=404, detail=f"No real-time data for {symbol}")

                return data

            except HTTPException:
                raise
            except Exception as e:
                logger.error(f"Real-time data error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.post("/streaming/stop")
        async def stop_streaming():
            """Stop all streaming services"""
            try:
                await self.streaming.stop_all_streams()

                return {
                    "status": "streaming_stopped",
                    "timestamp": datetime.now().isoformat()
                }

            except Exception as e:
                logger.error(f"Streaming stop error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.get("/portfolio/analysis/{symbol}")
        async def portfolio_analysis(symbol: str, portfolio_value: float = 10000.0):
            """Get comprehensive portfolio analysis for a symbol"""
            try:
                # Combine basic and enhanced analysis
                basic_analysis = await self.base_ai.get_ai_analysis(
                    f"Analyze {symbol} for portfolio optimization",
                    symbol,
                    "1d",
                    portfolio_value
                )

                enhanced_analysis = await self.enhanced_ai.enhanced_ai_analysis(
                    query=f"Provide detailed portfolio analysis for {symbol}",
                    symbol=symbol,
                    analysis_type="portfolio_optimization",
                    portfolio_value=portfolio_value
                )

                return {
                    "symbol": symbol,
                    "portfolio_value": portfolio_value,
                    "basic_analysis": basic_analysis,
                    "enhanced_analysis": enhanced_analysis,
                    "timestamp": datetime.now().isoformat()
                }

            except Exception as e:
                logger.error(f"Portfolio analysis error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.get("/market/overview")
        async def market_overview():
            """Get comprehensive market overview"""
            try:
                # Major market indices and symbols
                major_symbols = ["SPY", "QQQ", "IWM", "VIX", "AAPL", "MSFT", "GOOGL", "AMZN"]

                overview_data = {}
                for symbol in major_symbols:
                    real_time_data = await self.streaming.get_real_time_data(symbol)
                    if real_time_data:
                        overview_data[symbol] = real_time_data

                return {
                    "market_data": overview_data,
                    "last_updated": datetime.now().isoformat(),
                    "data_source": "real_time_streaming"
                }

            except Exception as e:
                logger.error(f"Market overview error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

        @self.app.post("/rag/initialize_sample_data")
        async def initialize_sample_data():
            """Initialize RAG system with sample financial data"""
            try:
                await self.rag_processor.initialize_sample_data()

                return {
                    "status": "success",
                    "message": "Sample data initialized in RAG system",
                    "timestamp": datetime.now().isoformat()
                }

            except Exception as e:
                logger.error(f"Sample data initialization error: {e}")
                raise HTTPException(status_code=500, detail=str(e))

    async def startup(self):
        """Initialize services on startup"""
        try:
            logger.info("Starting SuperNova Enhanced API...")

            # Initialize RAG system with sample data
            await self.rag_processor.initialize_sample_data()

            # Initialize streaming service
            await self.streaming.initialize()

            logger.info("SuperNova Enhanced API startup complete")

        except Exception as e:
            logger.error(f"Startup error: {e}")

    def run(self, host: str = "0.0.0.0", port: int = 8001, debug: bool = False):
        """Run the enhanced API server"""
        uvicorn.run(
            self.app,
            host=host,
            port=port,
            log_level="info" if not debug else "debug",
            reload=debug
        )

# Global API instance
enhanced_api = SuperNovaEnhancedAPI()

# Integration script for existing NovaSignal
async def integrate_with_existing_novaisignal():
    """Integrate enhanced AI with existing NovaSignal desktop app"""
    try:
        logger.info("Integrating with existing NovaSignal...")

        # Initialize all enhanced services
        await enhanced_api.startup()

        # Start default streaming for major symbols
        major_symbols = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]
        await streaming_service.start_market_data_stream(major_symbols)

        # Ingest SEC filings for major companies
        for symbol in major_symbols[:3]:  # Limit for demo
            await rag_processor.ingest_sec_filing(symbol, "10-K")

        logger.info("Integration with NovaSignal complete")

    except Exception as e:
        logger.error(f"Integration error: {e}")

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="SuperNova AI Enhanced Deployment")
    parser.add_argument("--mode", choices=["api", "integrate", "test"], default="api",
                      help="Deployment mode")
    parser.add_argument("--host", default="0.0.0.0", help="API host")
    parser.add_argument("--port", type=int, default=8001, help="API port")
    parser.add_argument("--debug", action="store_true", help="Debug mode")

    args = parser.parse_args()

    if args.mode == "api":
        # Run enhanced API server
        enhanced_api.run(host=args.host, port=args.port, debug=args.debug)

    elif args.mode == "integrate":
        # Integrate with existing NovaSignal
        asyncio.run(integrate_with_existing_novaisignal())

    elif args.mode == "test":
        # Run test suite
        async def test_enhanced_system():
            await enhanced_api.startup()

            # Test enhanced AI analysis
            result = await enhanced_ai_service.enhanced_ai_analysis(
                query="Should I buy Apple stock for long-term growth?",
                symbol="AAPL",
                analysis_type="comprehensive",
                portfolio_value=50000.0
            )

            print("Enhanced AI Analysis Result:")
            print(f"Confidence: {result['confidence_score']:.2f}")
            print(f"Analysis: {result['analysis'][:500]}...")

            # Test RAG system
            await rag_processor.ingest_sec_filing("AAPL", "10-K")
            print("RAG system test complete")

            print("All tests completed successfully!")

        asyncio.run(test_enhanced_system())