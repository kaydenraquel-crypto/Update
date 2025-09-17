"""
SuperNova Enhanced with Remote FinGPT + Claude Integration
========================================================

This is your ultimate dual-LLM architecture:
1. User types in NovaSuite chat
2. Claude API processes and understands the query
3. Remote FinGPT server provides financial analysis  
4. Claude API formats response naturally
5. User gets sophisticated, conversational financial advice

Perfect for your setup:
- Claude API for natural language understanding
- Remote GPU server for FinGPT processing
- Best performance with minimal local resource usage
"""

import asyncio
import json
import time
import logging
import os
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import aiohttp
import httpx

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SuperNovaEnhanced")

@dataclass
class RemoteFinGPTConfig:
    """Configuration for remote FinGPT server"""
    url: str = "http://localhost:8003"  # Your GPU server
    api_key: Optional[str] = None  # API key for authentication
    timeout: int = 30
    retry_attempts: int = 2
    health_check_interval: int = 300  # 5 minutes

@dataclass
class ClaudeConfig:
    """Configuration for Claude API"""
    api_key: str = ""
    model: str = "claude-3-5-sonnet-20241022"
    max_tokens: int = 1500
    temperature: float = 0.7

class SuperNovaEnhanced:
    """
    Enhanced SuperNova with Remote FinGPT + Claude Integration
    
    This class orchestrates the dual-LLM pipeline:
    Claude (Preprocessing) → Remote FinGPT → Claude (Formatting) → Response
    """
    
    def __init__(self, 
                 claude_config: ClaudeConfig,
                 fingpt_config: RemoteFinGPTConfig,
                 fallback_to_local: bool = True):
        """
        Initialize the enhanced SuperNova system
        
        Args:
            claude_config: Configuration for Claude API
            fingpt_config: Configuration for remote FinGPT server
            fallback_to_local: Whether to fallback to local FinGPT if remote fails
        """
        self.claude_config = claude_config
        self.fingpt_config = fingpt_config
        self.fallback_to_local = fallback_to_local
        
        # HTTP client for remote FinGPT
        self.http_client = None
        self.claude_client = None
        
        # Status tracking
        self.remote_fingpt_available = False
        self.claude_available = False
        self.last_health_check = 0
        
        # Fallback FinGPT (local)
        self.local_fingpt = None
        
        # Conversation context
        self.conversation_history = []
        
        logger.info("🌟 SuperNova Enhanced initialized")
        logger.info("🔄 Architecture: Claude + Remote FinGPT + Claude")
    
    async def initialize(self):
        """Initialize all components"""
        try:
            # Initialize HTTP client
            self.http_client = httpx.AsyncClient(timeout=self.fingpt_config.timeout)
            
            # Initialize Claude client
            await self._initialize_claude()
            
            # Check remote FinGPT availability
            await self._check_remote_fingpt_health()
            
            # Initialize local fallback if needed
            if self.fallback_to_local and not self.remote_fingpt_available:
                await self._initialize_local_fallback()
            
            logger.info("✅ SuperNova Enhanced initialization complete")
            return True
            
        except Exception as e:
            logger.error(f"❌ Initialization failed: {e}")
            return False
    
    async def _initialize_claude(self):
        """Initialize Claude API client"""
        try:
            if not self.claude_config.api_key:
                logger.warning("⚠️ No Claude API key provided, using fallback")
                self.claude_available = False
                return
                
            import anthropic
            self.claude_client = anthropic.AsyncAnthropic(api_key=self.claude_config.api_key)
            
            # Test Claude connection
            test_response = await self.claude_client.messages.create(
                model=self.claude_config.model,
                max_tokens=10,
                messages=[{"role": "user", "content": "Hello"}]
            )
            
            if test_response and test_response.content:
                self.claude_available = True
                logger.info("✅ Claude API connected successfully")
            else:
                self.claude_available = False
                logger.warning("⚠️ Claude API test failed")
                
        except ImportError:
            logger.warning("⚠️ Anthropic package not installed. Run: pip install anthropic")
            self.claude_available = False
        except Exception as e:
            logger.warning(f"⚠️ Claude initialization failed: {e}")
            self.claude_available = False
    
    async def _check_remote_fingpt_health(self):
        """Check if remote FinGPT server is available"""
        try:
            response = await self.http_client.get(f"{self.fingpt_config.url}/health")
            
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "healthy":
                    self.remote_fingpt_available = True
                    logger.info(f"✅ Remote FinGPT server healthy at {self.fingpt_config.url}")
                    return True
            
            self.remote_fingpt_available = False
            logger.warning(f"⚠️ Remote FinGPT server not healthy: {response.status_code}")
            return False
            
        except Exception as e:
            self.remote_fingpt_available = False
            logger.warning(f"⚠️ Cannot reach remote FinGPT server: {e}")
            return False
    
    async def _initialize_local_fallback(self):
        """Initialize local FinGPT as fallback"""
        try:
            from SuperNovaAdvisor import SuperNovaAdvisor
            self.local_fingpt = SuperNovaAdvisor()
            logger.info("✅ Local FinGPT fallback initialized")
        except Exception as e:
            logger.error(f"❌ Local FinGPT fallback failed: {e}")
    
    async def analyze_query(self, user_query: str, portfolio_value: float = 10000) -> Dict[str, Any]:
        """
        Main analysis pipeline: Claude → Remote FinGPT → Claude → Response
        
        Args:
            user_query: User's question/request
            portfolio_value: User's portfolio value for context
            
        Returns:
            Enhanced financial analysis with conversational response
        """
        start_time = time.time()
        
        try:
            # Step 1: Preprocess query with Claude
            logger.info("🧠 Step 1: Claude preprocessing query...")
            preprocessed = await self._claude_preprocess_query(user_query, portfolio_value)
            
            # Step 2: Get financial analysis from FinGPT
            logger.info("💰 Step 2: FinGPT financial analysis...")
            fingpt_analysis = await self._get_fingpt_analysis(preprocessed, portfolio_value)
            
            # Step 3: Format response with Claude
            logger.info("🎨 Step 3: Claude formatting response...")
            final_response = await self._claude_format_response(fingpt_analysis, user_query)
            
            processing_time = int((time.time() - start_time) * 1000)
            
            # Store in conversation history
            self.conversation_history.append({
                "user_query": user_query,
                "response": final_response,
                "timestamp": datetime.now().isoformat(),
                "processing_time_ms": processing_time
            })
            
            logger.info(f"✅ Enhanced analysis completed in {processing_time}ms")
            
            return {
                "success": True,
                "recommendation": final_response,
                "processing_time_ms": processing_time,
                "architecture": "claude_remote_fingpt_claude",
                "components_used": [
                    "claude_preprocessor",
                    "remote_fingpt" if self.remote_fingpt_available else "local_fingpt",
                    "claude_formatter"
                ]
            }
            
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"❌ Enhanced analysis failed: {e}")
            
            return {
                "success": False,
                "error": f"Analysis failed: {str(e)}",
                "processing_time_ms": processing_time,
                "architecture": "enhanced_error"
            }
    
    async def _claude_preprocess_query(self, user_query: str, portfolio_value: float) -> Dict[str, Any]:
        """Step 1: Use Claude to understand and preprocess the user query"""
        
        if not self.claude_available:
            # Fallback to simple preprocessing
            return {
                "intent": "trading_advice",
                "formatted_query": user_query,
                "user_context": {
                    "portfolio_value": portfolio_value,
                    "risk_tolerance": "moderate"
                }
            }
        
        preprocessing_prompt = f"""
        You are an expert financial query preprocessor. Analyze this user query and extract key information for a financial AI system.
        
        User Query: "{user_query}"
        Portfolio Value: ${portfolio_value:,.2f}
        
        Please analyze and respond with ONLY a JSON object (no other text) containing:
        {{
            "intent": "trading_advice|market_analysis|portfolio_review|general_question",
            "symbols_mentioned": ["SYMBOL1", "SYMBOL2"],
            "investment_amount": number or null,
            "risk_preference": "conservative|moderate|aggressive",
            "time_horizon": "short|medium|long",
            "specific_concerns": ["concern1", "concern2"],
            "formatted_query": "Clear, specific query for financial analysis"
        }}
        
        Focus on extracting the user's true intent and financial context.
        """
        
        try:
            response = await self.claude_client.messages.create(
                model=self.claude_config.model,
                max_tokens=500,
                temperature=0.3,
                messages=[{"role": "user", "content": preprocessing_prompt}]
            )
            
            response_text = response.content[0].text if response.content else "{}"
            
            # Parse JSON response
            try:
                return json.loads(response_text)
            except json.JSONDecodeError:
                logger.warning("⚠️ Claude preprocessing returned invalid JSON, using fallback")
                return {
                    "intent": "trading_advice",
                    "formatted_query": user_query,
                    "user_context": {"portfolio_value": portfolio_value}
                }
                
        except Exception as e:
            logger.warning(f"⚠️ Claude preprocessing failed: {e}")
            return {
                "intent": "trading_advice",
                "formatted_query": user_query,
                "user_context": {"portfolio_value": portfolio_value}
            }
    
    async def _get_fingpt_analysis(self, preprocessed_query: Dict[str, Any], portfolio_value: float) -> Dict[str, Any]:
        """Step 2: Get financial analysis from FinGPT (remote or local)"""
        
        formatted_query = preprocessed_query.get("formatted_query", "")
        
        # Try remote FinGPT first
        if self.remote_fingpt_available:
            try:
                return await self._query_remote_fingpt(formatted_query, portfolio_value)
            except Exception as e:
                logger.warning(f"⚠️ Remote FinGPT failed: {e}")
                # Mark as unavailable and try local fallback
                self.remote_fingpt_available = False
        
        # Fallback to local FinGPT
        if self.local_fingpt:
            try:
                recommendation = await self.local_fingpt.analyze_request(formatted_query, portfolio_value)
                
                # Convert to dictionary format
                return {
                    "action": recommendation.action,
                    "confidence": recommendation.confidence,
                    "symbol": recommendation.symbol,
                    "asset_class": recommendation.asset_class.value if hasattr(recommendation.asset_class, 'value') else str(recommendation.asset_class),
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
                    "analysis_duration_ms": recommendation.analysis_duration_ms,
                    "source": "local_fingpt"
                }
                
            except Exception as e:
                logger.error(f"❌ Local FinGPT failed: {e}")
                raise
        
        raise Exception("No FinGPT instance available (remote or local)")
    
    async def _query_remote_fingpt(self, query: str, portfolio_value: float) -> Dict[str, Any]:
        """Query the remote FinGPT server"""
        
        request_data = {
            "query": query,
            "portfolio_value": portfolio_value
        }
        
        # Prepare headers with authentication if API key is provided
        headers = {"Content-Type": "application/json"}
        if self.fingpt_config.api_key:
            headers["Authorization"] = f"Bearer {self.fingpt_config.api_key}"
        
        response = await self.http_client.post(
            f"{self.fingpt_config.url}/analyze",
            json=request_data,
            headers=headers
        )
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                result = data["recommendation"]
                result["source"] = "remote_fingpt"
                result["server_info"] = data.get("server_info", {})
                return result
            else:
                raise Exception(data.get("error", "Remote FinGPT analysis failed"))
        else:
            raise Exception(f"Remote FinGPT server error: {response.status_code}")
    
    async def _claude_format_response(self, fingpt_analysis: Dict[str, Any], original_query: str) -> Dict[str, Any]:
        """Step 3: Use Claude to format the response conversationally"""
        
        if not self.claude_available:
            # Return the FinGPT analysis as-is
            return fingpt_analysis
        
        formatting_prompt = f"""
        You are SuperNova, a billionaire-level AI trading advisor. Take this technical financial analysis and present it as a natural, engaging conversation response.
        
        Original User Question: "{original_query}"
        
        Technical Analysis Data:
        - Action: {fingpt_analysis.get('action', 'N/A')}
        - Symbol: {fingpt_analysis.get('symbol', 'N/A')}
        - Confidence: {fingpt_analysis.get('confidence', 0):.1%}
        - Entry Price: ${fingpt_analysis.get('entry_price', 0):.2f}
        - Target Price: ${fingpt_analysis.get('target_price', 0):.2f}
        - Stop Loss: ${fingpt_analysis.get('stop_loss', 0):.2f}
        - Rationale: {fingpt_analysis.get('rationale', 'No rationale provided')}
        
        Create a conversational response that:
        1. Directly addresses their question
        2. Explains the recommendation clearly
        3. Highlights key opportunities and risks
        4. Maintains your confident billionaire trader personality
        5. Uses appropriate emojis for engagement
        6. Feels like talking to a trusted trading mentor
        
        Respond as SuperNova would - experienced, confident, but always risk-aware.
        """
        
        try:
            response = await self.claude_client.messages.create(
                model=self.claude_config.model,
                max_tokens=self.claude_config.max_tokens,
                temperature=self.claude_config.temperature,
                messages=[{"role": "user", "content": formatting_prompt}]
            )
            
            if response and response.content:
                enhanced_rationale = response.content[0].text
                
                # Create enhanced response with Claude's formatting
                enhanced_response = fingpt_analysis.copy()
                enhanced_response["rationale"] = enhanced_rationale
                enhanced_response["enhanced_by"] = "claude"
                
                return enhanced_response
            
        except Exception as e:
            logger.warning(f"⚠️ Claude formatting failed: {e}")
        
        # Return original analysis if Claude formatting fails
        return fingpt_analysis
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        return {
            "architecture": "claude_remote_fingpt_claude",
            "version": "3.1.0",
            "components": {
                "claude_preprocessor": {
                    "status": "active" if self.claude_available else "inactive",
                    "model": self.claude_config.model if self.claude_available else "none"
                },
                "remote_fingpt": {
                    "status": "active" if self.remote_fingpt_available else "inactive",
                    "url": self.fingpt_config.url,
                    "last_health_check": self.last_health_check
                },
                "local_fingpt_fallback": {
                    "status": "active" if self.local_fingpt else "inactive"
                },
                "claude_formatter": {
                    "status": "active" if self.claude_available else "inactive"
                }
            },
            "conversation_history_length": len(self.conversation_history),
            "capabilities": [
                "Natural language understanding via Claude",
                "Remote GPU-accelerated financial analysis",
                "Conversational response formatting",
                "Multi-server architecture",
                "Intelligent fallback systems"
            ]
        }
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.http_client:
            await self.http_client.aclose()
        logger.info("🧹 SuperNova Enhanced cleanup complete")

# Factory function for easy initialization
async def create_enhanced_supernova(claude_api_key: str = "", 
                                  remote_fingpt_url: str = "http://localhost:8003",
                                  fingpt_api_key: str = "") -> SuperNovaEnhanced:
    """
    Create and initialize SuperNova Enhanced
    
    Args:
        claude_api_key: Your Claude API key (get from https://console.anthropic.com/)
        remote_fingpt_url: URL of your remote FinGPT server
        fingpt_api_key: API key for FinGPT server authentication
    
    Returns:
        Initialized SuperNovaEnhanced instance
    """
    
    # Load API keys from environment if not provided
    if not claude_api_key:
        claude_api_key = os.getenv('CLAUDE_API_KEY', '')
    
    if not fingpt_api_key:
        fingpt_api_key = os.getenv('FINGPT_API_KEY', '')
    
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
    
    supernova = SuperNovaEnhanced(
        claude_config=claude_config,
        fingpt_config=fingpt_config,
        fallback_to_local=True
    )
    
    await supernova.initialize()
    return supernova
