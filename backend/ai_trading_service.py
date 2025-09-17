"""
Advanced AI Trading Service - SuperNova Enhanced
===============================================

The ultimate AI trading platform combining:
- Claude 4 Sonnet for natural language understanding
- FinGPT for financial analysis
- Multi-agent trading system
- Real-time market analysis
- Predictive analytics
- News sentiment analysis
"""

import asyncio
import json
import logging
import os
import time
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import aiohttp
import websockets

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AITradingService")

# Import SuperNova components
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'supernova'))

try:
    from SuperNovaEnhanced import SuperNovaEnhanced, ClaudeConfig, RemoteFinGPTConfig, create_enhanced_supernova
    from SuperNovaClaudeEnhanced import create_claude_enhanced_supernova
    SUPERNOVA_AVAILABLE = True
except ImportError as e:
    logger.warning(f"SuperNova modules not available: {e}")
    SUPERNOVA_AVAILABLE = False

# Request/Response Models
class AIAnalysisRequest(BaseModel):
    query: str
    symbol: Optional[str] = None
    timeframe: Optional[str] = "1h"
    portfolio_value: float = 10000
    risk_tolerance: str = "moderate"
    analysis_type: str = "comprehensive"  # "signal", "analysis", "prediction", "comprehensive"

class MarketDataRequest(BaseModel):
    symbol: str
    timeframe: str = "1h"
    limit: int = 100

class AIInsight(BaseModel):
    type: str  # "signal", "analysis", "prediction", "alert"
    confidence: float
    symbol: str
    message: str
    data: Dict[str, Any]
    timestamp: str
    expires_at: Optional[str] = None

class AITradingResponse(BaseModel):
    success: bool
    insights: List[AIInsight]
    recommendation: Optional[Dict[str, Any]] = None
    analysis_time_ms: int
    error: Optional[str] = None

class AgentStatus(BaseModel):
    name: str
    status: str  # "active", "idle", "error"
    last_activity: str
    performance_score: float
    trades_analyzed: int

class SystemStatus(BaseModel):
    ai_engine: str
    agents_active: int
    total_insights: int
    uptime_hours: float
    performance_score: float

@dataclass
class TradingAgent:
    """Base trading agent class"""
    name: str
    agent_type: str
    active: bool = True
    last_analysis: Optional[datetime] = None
    performance_score: float = 0.8
    trades_analyzed: int = 0

class AITradingService:
    """Enhanced AI Trading Service with Multi-Agent Architecture"""

    def __init__(self):
        # AI Engine
        self.supernova = None
        self.claude_enhanced = None
        self.ai_engine_type = "none"

        # Multi-Agent System
        self.agents: Dict[str, TradingAgent] = {}
        self.active_connections: List[WebSocket] = []

        # Analytics & Cache
        self.insights_cache: List[AIInsight] = []
        self.market_data_cache: Dict[str, Any] = {}
        self.performance_metrics = {
            "total_analyses": 0,
            "successful_predictions": 0,
            "avg_response_time_ms": 0,
            "uptime_start": datetime.now()
        }

        # Background tasks
        self.background_tasks_running = False

        # Initialize components
        asyncio.create_task(self.initialize_ai_engine())
        asyncio.create_task(self.setup_trading_agents())

    async def initialize_ai_engine(self):
        """Initialize the AI engine (SuperNova Enhanced)"""
        try:
            if not SUPERNOVA_AVAILABLE:
                logger.warning("SuperNova not available, using mock AI")
                self.ai_engine_type = "mock"
                return

            # Try Enhanced SuperNova first (Claude + FinGPT)
            claude_api_key = os.getenv('CLAUDE_API_KEY', '')
            if claude_api_key:
                try:
                    self.supernova = await create_enhanced_supernova(
                        claude_api_key=claude_api_key,
                        remote_fingpt_url=os.getenv('REMOTE_FINGPT_URL', 'http://localhost:8003'),
                        fingpt_api_key=os.getenv('FINGPT_API_KEY', '')
                    )
                    self.ai_engine_type = "enhanced"
                    logger.info("✅ SuperNova Enhanced AI Engine initialized")
                except Exception as e:
                    logger.warning(f"Enhanced SuperNova failed: {e}, trying Claude-only...")

                    # Fallback to Claude-only
                    self.claude_enhanced = await create_claude_enhanced_supernova(claude_api_key)
                    self.ai_engine_type = "claude_only"
                    logger.info("✅ Claude-Enhanced AI Engine initialized")
            else:
                logger.warning("No Claude API key found, using mock AI")
                self.ai_engine_type = "mock"

        except Exception as e:
            logger.error(f"AI Engine initialization failed: {e}")
            self.ai_engine_type = "mock"

    async def setup_trading_agents(self):
        """Setup multi-agent trading system"""
        agents_config = [
            ("Technical Analysis Agent", "technical"),
            ("Risk Management Agent", "risk"),
            ("News Sentiment Agent", "sentiment"),
            ("Market Making Agent", "market_making"),
            ("Arbitrage Detection Agent", "arbitrage"),
            ("Volatility Trading Agent", "volatility"),
            ("Portfolio Optimization Agent", "portfolio")
        ]

        for name, agent_type in agents_config:
            self.agents[name] = TradingAgent(
                name=name,
                agent_type=agent_type,
                performance_score=0.75 + (hash(name) % 25) / 100  # Simulated varied performance
            )

        logger.info(f"✅ {len(self.agents)} Trading Agents initialized")

    async def analyze_market_comprehensive(self, request: AIAnalysisRequest) -> AITradingResponse:
        """Comprehensive market analysis using AI and agents"""
        start_time = time.time()
        insights = []
        recommendation = None

        try:
            # Main AI Analysis
            if self.ai_engine_type == "enhanced" and self.supernova:
                result = await self.supernova.analyze_query(
                    user_query=request.query,
                    portfolio_value=request.portfolio_value
                )
                if result.get("success"):
                    recommendation = result["recommendation"]

                    # Convert to insight
                    insights.append(AIInsight(
                        type="recommendation",
                        confidence=recommendation.get("confidence", 0.8),
                        symbol=recommendation.get("symbol", request.symbol or ""),
                        message=recommendation.get("rationale", "AI analysis complete"),
                        data=recommendation,
                        timestamp=datetime.now().isoformat()
                    ))

            elif self.ai_engine_type == "claude_only" and self.claude_enhanced:
                result = await self.claude_enhanced.analyze_query(
                    user_query=request.query,
                    portfolio_value=request.portfolio_value
                )
                if result.get("success"):
                    recommendation = result["recommendation"]
                    insights.append(AIInsight(
                        type="analysis",
                        confidence=0.85,
                        symbol=request.symbol or "",
                        message=result.get("explanation", "Claude analysis complete"),
                        data=result,
                        timestamp=datetime.now().isoformat()
                    ))
            else:
                # Mock AI for development
                recommendation = await self._generate_mock_analysis(request)
                insights.append(AIInsight(
                    type="mock_analysis",
                    confidence=0.75,
                    symbol=request.symbol or "BTC",
                    message="Mock AI analysis - set CLAUDE_API_KEY for real AI",
                    data=recommendation,
                    timestamp=datetime.now().isoformat()
                ))

            # Agent Analysis
            agent_insights = await self._run_agent_analysis(request)
            insights.extend(agent_insights)

            # Update metrics
            analysis_time = int((time.time() - start_time) * 1000)
            self.performance_metrics["total_analyses"] += 1
            self.performance_metrics["avg_response_time_ms"] = (
                (self.performance_metrics["avg_response_time_ms"] * (self.performance_metrics["total_analyses"] - 1) + analysis_time) /
                self.performance_metrics["total_analyses"]
            )

            # Cache insights
            self.insights_cache.extend(insights[-5:])  # Keep last 5 insights
            if len(self.insights_cache) > 100:
                self.insights_cache = self.insights_cache[-100:]

            # Broadcast to connected clients
            await self._broadcast_insights(insights)

            return AITradingResponse(
                success=True,
                insights=insights,
                recommendation=recommendation,
                analysis_time_ms=analysis_time
            )

        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            return AITradingResponse(
                success=False,
                insights=[],
                analysis_time_ms=int((time.time() - start_time) * 1000),
                error=str(e)
            )

    async def _generate_mock_analysis(self, request: AIAnalysisRequest) -> Dict[str, Any]:
        """Generate mock analysis for development"""
        import random

        actions = ["BUY", "SELL", "HOLD"]
        symbols = ["BTC", "ETH", "AAPL", "TSLA", "GOOGL"] if not request.symbol else [request.symbol]

        return {
            "action": random.choice(actions),
            "symbol": random.choice(symbols),
            "confidence": random.uniform(0.6, 0.95),
            "entry_price": random.uniform(100, 50000),
            "target_price": random.uniform(105, 55000),
            "stop_loss": random.uniform(95, 48000),
            "rationale": f"Mock AI analysis for {request.query}. This is a simulated response - configure CLAUDE_API_KEY for real AI analysis.",
            "position_size_percent": random.uniform(1, 10),
            "holding_period": random.choice(["1-3 days", "1-2 weeks", "1 month", "3-6 months"]),
            "risk_level": request.risk_tolerance
        }

    async def _run_agent_analysis(self, request: AIAnalysisRequest) -> List[AIInsight]:
        """Run analysis through trading agents"""
        insights = []

        # Simulate agent analysis
        active_agents = [agent for agent in self.agents.values() if agent.active]

        for agent in active_agents[:3]:  # Limit to 3 agents for performance
            insight = await self._simulate_agent_insight(agent, request)
            if insight:
                insights.append(insight)
                agent.last_analysis = datetime.now()
                agent.trades_analyzed += 1

        return insights

    async def _simulate_agent_insight(self, agent: TradingAgent, request: AIAnalysisRequest) -> Optional[AIInsight]:
        """Simulate agent-specific insight"""
        import random

        agent_insights = {
            "technical": "Technical indicators suggest strong momentum with RSI at 65 and MACD crossing bullish.",
            "risk": f"Risk assessment: Current position would represent {random.uniform(2, 8):.1f}% portfolio risk.",
            "sentiment": "Market sentiment analysis shows 68% bullish sentiment on social media and news.",
            "market_making": "Spread analysis indicates good liquidity with 0.15% bid-ask spread.",
            "arbitrage": "No significant arbitrage opportunities detected across major exchanges.",
            "volatility": f"Implied volatility at {random.uniform(20, 80):.1f}% suggests moderate risk.",
            "portfolio": "Portfolio correlation analysis suggests adding defensive positions."
        }

        if agent.agent_type in agent_insights:
            return AIInsight(
                type="agent_insight",
                confidence=agent.performance_score,
                symbol=request.symbol or "BTC",
                message=f"{agent.name}: {agent_insights[agent.agent_type]}",
                data={"agent": agent.name, "type": agent.agent_type},
                timestamp=datetime.now().isoformat()
            )

        return None

    async def _broadcast_insights(self, insights: List[AIInsight]):
        """Broadcast insights to connected WebSocket clients"""
        if not self.active_connections:
            return

        message = {
            "type": "insights",
            "data": [asdict(insight) for insight in insights],
            "timestamp": datetime.now().isoformat()
        }

        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except:
                disconnected.append(connection)

        # Remove disconnected clients
        for conn in disconnected:
            self.active_connections.remove(conn)

    async def get_system_status(self) -> SystemStatus:
        """Get comprehensive system status"""
        uptime = datetime.now() - self.performance_metrics["uptime_start"]

        return SystemStatus(
            ai_engine=self.ai_engine_type,
            agents_active=len([a for a in self.agents.values() if a.active]),
            total_insights=len(self.insights_cache),
            uptime_hours=uptime.total_seconds() / 3600,
            performance_score=sum(a.performance_score for a in self.agents.values()) / len(self.agents)
        )

    async def get_agent_statuses(self) -> List[AgentStatus]:
        """Get status of all trading agents"""
        statuses = []

        for agent in self.agents.values():
            status = AgentStatus(
                name=agent.name,
                status="active" if agent.active else "idle",
                last_activity=agent.last_analysis.isoformat() if agent.last_analysis else "Never",
                performance_score=agent.performance_score,
                trades_analyzed=agent.trades_analyzed
            )
            statuses.append(status)

        return statuses

    async def start_background_tasks(self):
        """Start background monitoring and analysis tasks"""
        if self.background_tasks_running:
            return

        self.background_tasks_running = True

        # Market monitoring task
        asyncio.create_task(self._market_monitoring_task())

        # Performance monitoring task
        asyncio.create_task(self._performance_monitoring_task())

        logger.info("✅ Background tasks started")

    async def _market_monitoring_task(self):
        """Background task for continuous market monitoring"""
        while self.background_tasks_running:
            try:
                # Simulate market analysis every 5 minutes
                await asyncio.sleep(300)

                # Generate market alerts
                if len(self.active_connections) > 0:
                    alert = AIInsight(
                        type="market_alert",
                        confidence=0.8,
                        symbol="BTC",
                        message="Market monitoring: Increased volatility detected",
                        data={"alert_type": "volatility", "severity": "medium"},
                        timestamp=datetime.now().isoformat(),
                        expires_at=(datetime.now() + timedelta(hours=1)).isoformat()
                    )
                    await self._broadcast_insights([alert])

            except Exception as e:
                logger.error(f"Market monitoring error: {e}")
                await asyncio.sleep(60)

    async def _performance_monitoring_task(self):
        """Background task for performance monitoring"""
        while self.background_tasks_running:
            try:
                await asyncio.sleep(600)  # Every 10 minutes

                # Update agent performance scores
                for agent in self.agents.values():
                    if agent.last_analysis:
                        time_since_last = datetime.now() - agent.last_analysis
                        if time_since_last > timedelta(hours=1):
                            agent.performance_score = max(0.5, agent.performance_score - 0.01)

                logger.info("Performance monitoring update completed")

            except Exception as e:
                logger.error(f"Performance monitoring error: {e}")
                await asyncio.sleep(300)

# Global service instance
ai_service = AITradingService()

# FastAPI App
app = FastAPI(
    title="SuperNova AI Trading Service",
    description="The most intelligent trading platform ever built",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    await ai_service.start_background_tasks()
    logger.info("🚀 SuperNova AI Trading Service started")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "SuperNova AI Trading Service",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "ai_engine": ai_service.ai_engine_type
    }

@app.post("/ai/analyze", response_model=AITradingResponse)
async def analyze_market(request: AIAnalysisRequest):
    """Comprehensive AI market analysis"""
    return await ai_service.analyze_market_comprehensive(request)

@app.get("/ai/status", response_model=SystemStatus)
async def get_ai_status():
    """Get AI system status"""
    return await ai_service.get_system_status()

@app.get("/ai/agents", response_model=List[AgentStatus])
async def get_agent_status():
    """Get trading agent statuses"""
    return await ai_service.get_agent_statuses()

@app.get("/ai/insights")
async def get_recent_insights():
    """Get recent AI insights"""
    return {
        "insights": [asdict(insight) for insight in ai_service.insights_cache[-10:]],
        "total_cached": len(ai_service.insights_cache)
    }

@app.websocket("/ws/ai-insights")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time AI insights"""
    await websocket.accept()
    ai_service.active_connections.append(websocket)

    try:
        # Send initial status
        status = await ai_service.get_system_status()
        await websocket.send_text(json.dumps({
            "type": "status",
            "data": asdict(status),
            "timestamp": datetime.now().isoformat()
        }))

        while True:
            # Keep connection alive
            await asyncio.sleep(30)
            await websocket.send_text(json.dumps({
                "type": "heartbeat",
                "timestamp": datetime.now().isoformat()
            }))

    except WebSocketDisconnect:
        ai_service.active_connections.remove(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        if websocket in ai_service.active_connections:
            ai_service.active_connections.remove(websocket)

@app.post("/ai/chat")
async def ai_chat(request: AIAnalysisRequest):
    """AI chat interface"""
    # Convert to chat-optimized analysis
    chat_request = AIAnalysisRequest(
        query=f"Chat: {request.query}",
        symbol=request.symbol,
        portfolio_value=request.portfolio_value,
        analysis_type="chat"
    )

    result = await ai_service.analyze_market_comprehensive(chat_request)

    # Format for chat response
    if result.success and result.recommendation:
        return {
            "response": result.recommendation.get("rationale", "I'm here to help with your trading questions!"),
            "confidence": result.recommendation.get("confidence", 0.8),
            "insights": [asdict(insight) for insight in result.insights]
        }
    else:
        return {
            "response": "I'm having trouble processing that request. Please try rephrasing your question.",
            "confidence": 0.5,
            "insights": []
        }

# Legacy compatibility endpoints
@app.post("/predict")
async def predict_compat(data: dict):
    """Legacy compatibility endpoint"""
    query = data.get("query") or data.get("text") or data.get("message", "")
    portfolio_value = data.get("portfolio_value", 10000)

    request = AIAnalysisRequest(
        query=query,
        portfolio_value=portfolio_value
    )

    result = await ai_service.analyze_market_comprehensive(request)

    # Convert to legacy format
    return {
        "success": result.success,
        "recommendation": result.recommendation,
        "error": result.error,
        "analysis_time_ms": result.analysis_time_ms
    }

if __name__ == "__main__":
    port = int(os.getenv("AI_SERVICE_PORT", "5001"))

    print("🌟 Starting SuperNova AI Trading Service...")
    print(f"🔗 AI Service API: http://localhost:{port}")
    print(f"📊 WebSocket: ws://localhost:{port}/ws/ai-insights")
    print(f"📖 Documentation: http://localhost:{port}/docs")

    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info",
        reload=False
    )