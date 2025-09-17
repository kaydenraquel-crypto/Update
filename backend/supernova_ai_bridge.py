"""
SuperNova AI Bridge - REAL AI Integration
==========================================

This bridge provides access to the genuine AI-powered SuperNova system.
No more fake responses - this uses real LLM APIs when available.
"""

import sys
import os
import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Load environment variables
try:
    from dotenv import load_dotenv
    # Load .env first (template with defaults)
    load_dotenv(dotenv_path='.env')
    # Load .env.local second (personal keys override defaults)
    load_dotenv(dotenv_path='.env.local', override=True)
    print("[ENV] Loaded environment variables from .env and .env.local")
except ImportError:
    print("[ENV] python-dotenv not installed, using system environment variables only")
except Exception as e:
    print(f"[ENV] Failed to load environment files: {e}")

# Add the supernova directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'supernova'))

try:
    sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'supernova'))
    from SuperNovaAI import get_supernova_ai
    AI_AVAILABLE = True
except ImportError as e:
    print(f"SuperNova AI not available: {e}")
    AI_AVAILABLE = False

# Request/Response models
class AIAnalysisRequest(BaseModel):
    query: str
    portfolio_value: float = 10000
    user_id: Optional[str] = None

class AIAnalysisResponse(BaseModel):
    success: bool
    recommendation: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    analysis_time_ms: int = 0
    ai_powered: bool = False
    source: str = "unknown"

class SuperNovaAIBridge:
    """Bridge service for real AI-powered SuperNova analysis"""

    def __init__(self):
        self.app = FastAPI(
            title="SuperNova AI Bridge",
            description="Real AI-powered trading analysis service",
            version="2.0.0"
        )

        # Add CORS middleware
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        self.supernova_ai = None
        if AI_AVAILABLE:
            self.supernova_ai = get_supernova_ai()
            print("[OK] SuperNova AI Bridge initialized with REAL AI")
        else:
            print("[ERROR] SuperNova AI not available - check imports")

        self._setup_routes()

    def _setup_routes(self):
        """Setup API routes"""

        @self.app.get("/health")
        async def health_check():
            """Health check with AI status"""
            if self.supernova_ai:
                ai_status = self.supernova_ai.get_ai_status()
                return {
                    "status": "healthy",
                    "service": "supernova_ai_bridge",
                    "ai_status": ai_status,
                    "timestamp": datetime.now().isoformat()
                }
            else:
                return {
                    "status": "degraded",
                    "service": "supernova_ai_bridge",
                    "error": "SuperNova AI not available",
                    "timestamp": datetime.now().isoformat()
                }

        @self.app.get("/ai-status")
        async def get_ai_status():
            """Get detailed AI service status"""
            if self.supernova_ai:
                return self.supernova_ai.get_ai_status()
            else:
                return {
                    "ai_available": False,
                    "error": "SuperNova AI service not initialized",
                    "recommendations": {
                        "install_dependencies": "pip install openai anthropic",
                        "configure_keys": "Set OPENAI_API_KEY or ANTHROPIC_API_KEY"
                    }
                }

        @self.app.post("/api/analyze", response_model=AIAnalysisResponse)
        async def analyze_query(request: AIAnalysisRequest):
            """Get real AI-powered trading analysis"""

            if not self.supernova_ai:
                return AIAnalysisResponse(
                    success=False,
                    error="SuperNova AI service not available",
                    analysis_time_ms=0,
                    ai_powered=False,
                    source="service_unavailable"
                )

            try:
                start_time = datetime.now()

                # Get real AI analysis
                result = await self.supernova_ai.analyze_query(
                    request.query,
                    request.portfolio_value
                )

                end_time = datetime.now()
                processing_time = int((end_time - start_time).total_seconds() * 1000)

                return AIAnalysisResponse(
                    success=True,
                    recommendation=result,
                    analysis_time_ms=processing_time,
                    ai_powered=result.get("ai_powered", False),
                    source=result.get("source", "unknown")
                )

            except Exception as e:
                print(f"[ERROR] Analysis failed: {str(e)}")
                return AIAnalysisResponse(
                    success=False,
                    error=f"Analysis failed: {str(e)}",
                    analysis_time_ms=0,
                    ai_powered=False,
                    source="error"
                )

        @self.app.get("/api/test/{symbol}")
        async def test_ai_analysis(symbol: str):
            """Test AI analysis with a specific symbol"""
            if not self.supernova_ai:
                raise HTTPException(status_code=503, detail="AI service not available")

            test_query = f"Should I buy {symbol.upper()} stock? What's your analysis?"

            try:
                result = await self.supernova_ai.analyze_query(test_query, 10000)
                return {
                    "test_query": test_query,
                    "result": result,
                    "timestamp": datetime.now().isoformat()
                }
            except Exception as e:
                raise HTTPException(status_code=500, detail=f"Test failed: {str(e)}")

    async def start_server(self, host: str = "0.0.0.0", port: int = 8002):
        """Start the bridge server"""
        print(f"[BRIDGE] Starting SuperNova AI Bridge on {host}:{port}")

        config = uvicorn.Config(
            app=self.app,
            host=host,
            port=port,
            log_level="info"
        )
        server = uvicorn.Server(config)
        await server.serve()


async def main():
    """Main entry point"""
    bridge = SuperNovaAIBridge()
    await bridge.start_server()


if __name__ == "__main__":
    asyncio.run(main())