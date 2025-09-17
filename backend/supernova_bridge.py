"""
SuperNova Integration Bridge for NovaSignal Desktop
==================================================

This bridge connects the SuperNova AI Advisor with NovaSignal's backend,
allowing the desktop UI to query SuperNova for trading recommendations
and display them directly on charts.
"""

import sys
import os
import asyncio
import json
from datetime import datetime
from typing import Dict, Any, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Add the supernova directory to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'supernova'))

try:
    from SuperNovaAdvisor import SuperNovaAdvisor, SuperNovaRecommendation
    from SuperNovaDualLLM import create_supernova_dual_llm, SuperNovaOrchestrator
    from SuperNovaEnhanced import SuperNovaEnhanced, ClaudeConfig, RemoteFinGPTConfig
    from SuperNovaClaudeEnhanced import create_claude_enhanced_supernova
    SUPERNOVA_AVAILABLE = True
    DUAL_LLM_AVAILABLE = True
    ENHANCED_AVAILABLE = True
    CLAUDE_ENHANCED_AVAILABLE = True
except ImportError as e:
    print(f"SuperNova modules not available: {e}")
    SUPERNOVA_AVAILABLE = False
    DUAL_LLM_AVAILABLE = False
    ENHANCED_AVAILABLE = False
    CLAUDE_ENHANCED_AVAILABLE = False

# Request/Response models for API
class SuperNovaRequest(BaseModel):
    query: str
    portfolio_value: float = 10000
    user_id: Optional[str] = None

class SuperNovaResponse(BaseModel):
    success: bool
    recommendation: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    analysis_time_ms: int = 0

class SuperNovaService:
    """Service class to manage SuperNova AI interactions with Claude-Enhanced Architecture"""
    
    def __init__(self, use_dual_llm: bool = True, use_local_models: bool = True, use_enhanced: bool = True, use_claude_enhanced: bool = True):
        self.supernova = None
        self.dual_llm_orchestrator = None
        self.enhanced_supernova = None
        self.claude_enhanced_supernova = None
        self.is_available = SUPERNOVA_AVAILABLE
        self.use_dual_llm = use_dual_llm and DUAL_LLM_AVAILABLE
        self.use_enhanced = use_enhanced and ENHANCED_AVAILABLE
        self.use_claude_enhanced = use_claude_enhanced and CLAUDE_ENHANCED_AVAILABLE
        self.architecture = "unknown"
        
        if self.is_available:
            # Priority 1: Claude-Enhanced SuperNova (Claude Sonnet 4 only)
            if self.use_claude_enhanced:
                try:
                    claude_api_key = os.getenv('CLAUDE_API_KEY', '')
                    
                    if claude_api_key:
                        print("🚀 Initializing Claude-Enhanced SuperNova (Claude Sonnet 4)...")
                        
                        # This will be initialized asynchronously on first request
                        self.architecture = "claude_enhanced"
                        print("✨ Claude-Enhanced SuperNova configured")
                        print("🧠 Architecture: Claude Sonnet 4 Financial Analysis")
                        
                        # Flag to initialize on first request
                        self._claude_enhanced_initialized = False
                    else:
                        print("⚠️ No Claude API key found, Claude-Enhanced SuperNova disabled")
                        print("💡 Set CLAUDE_API_KEY environment variable to enable")
                        self.use_claude_enhanced = False
                        
                except Exception as e:
                    print(f"⚠️ Claude-Enhanced SuperNova initialization failed: {e}")
                    self.use_claude_enhanced = False
            
            # Priority 2: Enhanced SuperNova (Claude + Remote FinGPT) - fallback
            if not self.use_claude_enhanced and self.use_enhanced:
                try:
                    # Get configuration from environment
                    claude_api_key = os.getenv('CLAUDE_API_KEY', '')
                    remote_fingpt_url = os.getenv('REMOTE_FINGPT_URL', 'http://localhost:8003')
                    fingpt_api_key = os.getenv('FINGPT_API_KEY', '')
                    
                    if claude_api_key:
                        print("🚀 Initializing Enhanced SuperNova (Claude + Remote FinGPT)...")
                        
                        claude_config = ClaudeConfig(
                            api_key=claude_api_key,
                            model="claude-sonnet-4-20250514",
                            max_tokens=2000,
                            temperature=0.7
                        )
                        
                        fingpt_config = RemoteFinGPTConfig(
                            url=remote_fingpt_url,
                            api_key=fingpt_api_key if fingpt_api_key else None,
                            timeout=30,
                            retry_attempts=2
                        )
                        
                        self.enhanced_supernova = SuperNovaEnhanced(
                            claude_config=claude_config,
                            fingpt_config=fingpt_config,
                            fallback_to_local=True
                        )
                        
                        self.architecture = "enhanced_claude_fingpt"
                        print("✨ Enhanced SuperNova initialized (Claude + Remote FinGPT)")
                        print("🧠 Architecture: Claude → Remote FinGPT → Claude")
                        
                        # Initialize asynchronously on first request
                        self._enhanced_initialized = False
                    else:
                        print("⚠️ No Claude API key found, Enhanced SuperNova disabled")
                        print("💡 Set CLAUDE_API_KEY environment variable to enable")
                        self.use_enhanced = False
                        
                except Exception as e:
                    print(f"⚠️ Enhanced SuperNova initialization failed: {e}")
                    self.use_enhanced = False
            
            # Fallback to Dual-LLM if Enhanced not available
            if not self.use_enhanced and self.use_dual_llm:
                try:
                    # Initialize Dual-LLM SuperNova
                    self.dual_llm_orchestrator = create_supernova_dual_llm(use_local_models=use_local_models)
                    # Initialize the LLMs asynchronously (will be done on first request)
                    self.architecture = "dual_llm"
                    print("🚀 SuperNova Dual-LLM Architecture initialized")
                    print("📡 Pipeline: User → Preprocessor LLM → FinGPT → Formatter LLM → User")
                except Exception as e:
                    print(f"⚠️ Dual-LLM initialization failed: {e}")
                    print("🔄 Falling back to standard SuperNova...")
                    self.use_dual_llm = False
            
            # Final fallback to standard SuperNova
            if not self.use_enhanced and not self.use_dual_llm:
                # Fallback to standard SuperNova
                self.supernova = SuperNovaAdvisor()
                self.architecture = "standard_fingpt"
                print("🌟 SuperNova AI Advisor Bridge initialized (Standard)")
        else:
            print("❌ SuperNova AI Advisor not available")

    async def get_recommendation(self, query: str, portfolio_value: float = 10000) -> SuperNovaResponse:
        """Get a trading recommendation from SuperNova (Claude-Enhanced, Enhanced, Dual-LLM, or Standard)"""
        
        if not self.is_available:
            return SuperNovaResponse(
                success=False,
                error="SuperNova AI Advisor not available",
                analysis_time_ms=0
            )
        
        try:
            start_time = datetime.now()
            
            # Priority 1: Claude-Enhanced SuperNova (Claude Sonnet 4)
            if self.use_claude_enhanced:
                # Ensure Claude-Enhanced SuperNova is initialized
                await self._ensure_claude_enhanced_initialized()
                
                if self.claude_enhanced_supernova:
                    result = await self.claude_enhanced_supernova.analyze_query(
                        user_query=query,
                        portfolio_value=portfolio_value
                    )
                    
                    if result.get("success"):
                        return SuperNovaResponse(
                            success=True,
                            recommendation=result["recommendation"],
                            analysis_time_ms=result["processing_time_ms"]
                        )
                    else:
                        print(f"⚠️ Claude-Enhanced SuperNova failed: {result.get('error')}")
                        print("🔄 Falling back to Enhanced SuperNova...")
            
            # Priority 2: Enhanced SuperNova (Claude + Remote FinGPT)
            if self.use_enhanced and self.enhanced_supernova:
                # Ensure Enhanced SuperNova is initialized
                await self._ensure_enhanced_initialized()
                
                result = await self.enhanced_supernova.analyze_query(
                    user_query=query,
                    portfolio_value=portfolio_value
                )
                
                if result.get("success"):
                    return SuperNovaResponse(
                        success=True,
                        recommendation=result["recommendation"],
                        analysis_time_ms=result["processing_time_ms"]
                    )
                else:
                    print(f"⚠️ Enhanced SuperNova failed: {result.get('error')}")
                    print("🔄 Falling back to Dual-LLM...")
                    # Fall through to Dual-LLM
            
            # Priority 2: Dual-LLM Architecture
            if self.use_dual_llm and self.dual_llm_orchestrator:
                # Use Dual-LLM Architecture
                await self._ensure_dual_llm_initialized()
                
                context = {"portfolio_value": portfolio_value}
                response = await self.dual_llm_orchestrator.process_user_query(query, context)
                
                if response["success"]:
                    return SuperNovaResponse(
                        success=True,
                        recommendation=response["recommendation"],
                        analysis_time_ms=response["processing_time_ms"]
                    )
                else:
                    print(f"⚠️ Dual-LLM failed: {response.get('error')}")
                    print("🔄 Falling back to Standard SuperNova...")
                    # Fall through to Standard
            
            # Priority 3: Standard SuperNova (Final fallback)
            if self.supernova:
                # Get recommendation from standard SuperNova
                recommendation = await self.supernova.analyze_request(query, portfolio_value)
                
                end_time = datetime.now()
                analysis_time = int((end_time - start_time).total_seconds() * 1000)
                
                # Convert to dictionary for JSON serialization
                rec_dict = {
                    "action": recommendation.action,
                    "confidence": recommendation.confidence,
                    "symbol": recommendation.symbol,
                    "asset_class": recommendation.asset_class.value,
                    "entry_price": recommendation.entry_price,
                    "target_price": recommendation.target_price,
                    "stop_loss": recommendation.stop_loss,
                    "position_size_percent": recommendation.position_size_percent,
                    "probability_of_success": recommendation.probability_of_success,
                    "expected_return": recommendation.expected_return,
                    "max_drawdown_risk": recommendation.max_drawdown_risk,
                    "holding_period": recommendation.holding_period,
                    "rationale": recommendation.rationale,
                    "key_factors": recommendation.key_factors,
                    "risk_warnings": recommendation.risk_warnings,
                    "market_context": recommendation.market_context,
                    "timestamp": recommendation.timestamp.isoformat(),
                    "analysis_duration_ms": recommendation.analysis_duration_ms
                }
                
                return SuperNovaResponse(
                    success=True,
                    recommendation=rec_dict,
                    analysis_time_ms=analysis_time
                )
            
            # If we reach here, all fallbacks failed
            end_time = datetime.now()
            analysis_time = int((end_time - start_time).total_seconds() * 1000)
            
            return SuperNovaResponse(
                success=False,
                error="All SuperNova components failed or are unavailable",
                analysis_time_ms=analysis_time
            )
            
        except Exception as e:
            return SuperNovaResponse(
                success=False,
                error=f"SuperNova analysis failed: {str(e)}",
                analysis_time_ms=0
            )

    async def _ensure_claude_enhanced_initialized(self):
        """Ensure Claude-Enhanced SuperNova is initialized"""
        if not getattr(self, '_claude_enhanced_initialized', False):
            claude_api_key = os.getenv('CLAUDE_API_KEY', '')
            self.claude_enhanced_supernova = await create_claude_enhanced_supernova(claude_api_key)
            self._claude_enhanced_initialized = True
    
    async def _ensure_enhanced_initialized(self):
        """Ensure Enhanced SuperNova is initialized"""
        if self.enhanced_supernova and not getattr(self, '_enhanced_initialized', False):
            await self.enhanced_supernova.initialize()
            self._enhanced_initialized = True
    
    async def _ensure_dual_llm_initialized(self):
        """Ensure Dual-LLM components are initialized"""
        if self.dual_llm_orchestrator and not self.dual_llm_orchestrator.preprocessor_llm:
            await self.dual_llm_orchestrator.initialize_llms()
    
    def get_status(self) -> Dict[str, Any]:
        """Get SuperNova system status"""
        
        if not self.is_available:
            return {
                "available": False,
                "error": "SuperNova AI Advisor not available",
                "architecture": "none"
            }
        
        base_status = {
            "available": True,
            "architecture": self.architecture,
            "claude_enhanced_enabled": self.use_claude_enhanced,
            "enhanced_enabled": self.use_enhanced,
            "dual_llm_enabled": self.use_dual_llm
        }
        
        # Priority 1: Claude-Enhanced SuperNova status
        if self.use_claude_enhanced and hasattr(self, 'claude_enhanced_supernova') and self.claude_enhanced_supernova:
            claude_enhanced_status = self.claude_enhanced_supernova.get_system_status()
            base_status.update(claude_enhanced_status)
            base_status["name"] = "SuperNova Claude-Enhanced"
            base_status["description"] = "Claude Sonnet 4 Financial Analysis"
            return base_status
        elif self.use_claude_enhanced:
            base_status.update({
                "name": "SuperNova Claude-Enhanced",
                "description": "Claude Sonnet 4 Financial Analysis (Not Initialized)",
                "architecture": "claude_enhanced",
                "version": "1.0.0"
            })
            return base_status
        
        # Priority 2: Enhanced SuperNova status
        elif self.use_enhanced and self.enhanced_supernova:
            enhanced_status = self.enhanced_supernova.get_system_status()
            base_status.update(enhanced_status)
            base_status["name"] = "SuperNova Enhanced"
            base_status["description"] = "Claude + Remote FinGPT + Claude Architecture"
            return base_status
        elif self.use_dual_llm and self.dual_llm_orchestrator:
            # Get Dual-LLM status
            dual_status = self.dual_llm_orchestrator.get_system_status()
            base_status.update(dual_status)
            
            # Add SuperNova core status info
            base_status["name"] = "SuperNova Dual-LLM"
            base_status["version"] = "3.0.0"
            base_status["personality"] = "Enhanced billionaire trader with dual-LLM reasoning"
            base_status["capabilities"] = [
                "Natural language understanding (Preprocessor LLM)",
                "Deep financial analysis (FinGPT Core)",
                "Conversational response formatting (Formatter LLM)",
                "Context-aware recommendations",
                "Multi-step reasoning pipeline",
                "Enhanced user experience"
            ]
        elif self.supernova:
            # Get standard SuperNova status
            status = self.supernova.get_system_status()
            base_status.update(status)
            base_status["architecture"] = "standard_fingpt"
        
        return base_status

# Global service instance with Claude-Enhanced SuperNova Architecture
# Priority: Claude-Enhanced (Claude Sonnet 4) > Enhanced (Claude + FinGPT) > Dual-LLM > Standard
supernova_service = SuperNovaService(use_claude_enhanced=True, use_enhanced=True, use_dual_llm=True, use_local_models=True)

# FastAPI endpoints for integration
app = FastAPI(title="SuperNova Bridge API", version="1.0.0")

@app.post("/supernova/analyze", response_model=SuperNovaResponse)
async def analyze_request(request: SuperNovaRequest):
    """
    Analyze a trading request using SuperNova AI
    
    Example request:
    {
        "query": "I want to invest $100 in high-risk crypto, what do you recommend?",
        "portfolio_value": 10000
    }
    """
    return await supernova_service.get_recommendation(
        query=request.query,
        portfolio_value=request.portfolio_value
    )

@app.get("/supernova/status")
async def get_supernova_status():
    """Get SuperNova system status"""
    return supernova_service.get_status()

@app.get("/supernova/demo")
async def demo_queries():
    """Get some demo queries to test SuperNova"""
    return {
        "demo_queries": [
            "I want to invest $100 in high-risk crypto, what do you recommend?",
            "I'm conservative and want to put $500 in stocks",
            "What's the best crypto for a quick swing trade?",
            "Give me a safe investment for my retirement funds",
            "I want to YOLO $1000 into something with moon potential",
            "What stock should I buy for the AI revolution?",
            "I think the market is going to crash, how should I position?",
            "What's your opinion on Bitcoin right now?",
            "I have $50,000 to invest, what's your top pick?",
            "Show me a good forex trade for this week"
        ],
        "instructions": "Use these queries with the /supernova/analyze endpoint"
    }

# Utility functions for NovaSignal integration
def format_supernova_for_chart(recommendation: Dict[str, Any]) -> Dict[str, Any]:
    """Format SuperNova recommendation for chart display"""
    
    if not recommendation:
        return {}
    
    return {
        "type": "supernova_signal",
        "action": recommendation.get("action", "HOLD"),
        "symbol": recommendation.get("symbol", ""),
        "price": recommendation.get("entry_price", 0),
        "target": recommendation.get("target_price", 0),
        "stop_loss": recommendation.get("stop_loss", 0),
        "confidence": recommendation.get("confidence", 0),
        "rationale": recommendation.get("rationale", ""),
        "timestamp": recommendation.get("timestamp", ""),
        "style": {
            "color": "#00FF88" if recommendation.get("action") == "BUY" else "#FF4444",
            "icon": "🌟",
            "size": "large"
        }
    }

def create_supernova_annotation(recommendation: Dict[str, Any]) -> Dict[str, Any]:
    """Create chart annotation from SuperNova recommendation"""
    
    if not recommendation:
        return {}
    
    action = recommendation.get("action", "HOLD")
    symbol = recommendation.get("symbol", "")
    confidence = recommendation.get("confidence", 0)
    
    return {
        "x": recommendation.get("timestamp", ""),
        "y": recommendation.get("entry_price", 0),
        "text": f"🌟 SuperNova: {action} {symbol}\nConfidence: {confidence:.1%}",
        "showarrow": True,
        "arrowhead": 2,
        "arrowsize": 1,
        "arrowwidth": 2,
        "arrowcolor": "#00FF88" if action == "BUY" else "#FF4444",
        "bgcolor": "#1e1e1e",
        "bordercolor": "#00FF88" if action == "BUY" else "#FF4444",
        "borderwidth": 2,
        "font": {
            "color": "white",
            "size": 12
        }
    }

if __name__ == "__main__":
    # Test the bridge
    import uvicorn
    
    print("🚀 Starting SuperNova Bridge API...")
    print("Visit http://localhost:8002/docs for API documentation")
    print("Visit http://localhost:8002/supernova/demo for demo queries")
    
    uvicorn.run(app, host="0.0.0.0", port=8002, log_level="info")
