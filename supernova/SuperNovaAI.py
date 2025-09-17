"""
SuperNova AI - REAL AI-Powered Trading Advisor
============================================

This is a genuine AI implementation that:
1. Uses actual LLM APIs (OpenAI, Anthropic) when available
2. Provides honest responses about AI availability
3. Gives real-time, contextual analysis
4. Falls back gracefully with clear disclaimers
"""

import asyncio
import json
import logging
import os
import time
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import aiohttp
import openai
from anthropic import AsyncAnthropic

# Load environment variables for API keys
try:
    from dotenv import load_dotenv
    # Load .env first (template with defaults)
    load_dotenv(dotenv_path='.env')
    # Load .env.local second (personal keys override defaults)
    load_dotenv(dotenv_path='.env.local', override=True)
except ImportError:
    pass  # dotenv not available, use system environment

# Import our secure config
from FinRobotConfig import get_finrobot_config

logger = logging.getLogger("SuperNovaAI")

@dataclass
class AIResponse:
    """Structure for AI responses with metadata"""
    success: bool
    content: Dict[str, Any]
    source: str  # "openai", "anthropic", "finrobot", "fallback"
    processing_time_ms: int
    error: Optional[str] = None

class SuperNovaAI:
    """
    Real AI-powered trading advisor that provides genuine analysis.

    Features:
    - Uses real LLM APIs when available
    - Honest about AI availability status
    - Contextual, real-time analysis
    - Graceful fallbacks with clear disclaimers
    """

    def __init__(self):
        self.config = get_finrobot_config()
        self.openai_client = None
        self.anthropic_client = None
        self.ai_available = False

        # Initialize AI clients
        self._initialize_ai_clients()

        logger.info(f"SuperNovaAI initialized - AI available: {self.ai_available}")

    def _initialize_ai_clients(self):
        """Initialize available AI clients"""
        try:
            # Initialize OpenAI
            openai_key = self.config.get_api_key("openai")
            if openai_key:
                self.openai_client = openai.AsyncOpenAI(api_key=openai_key)
                logger.info("✅ OpenAI client initialized")

            # Initialize Anthropic
            anthropic_key = os.getenv("ANTHROPIC_API_KEY")
            if anthropic_key:
                self.anthropic_client = AsyncAnthropic(api_key=anthropic_key)
                logger.info("✅ Anthropic client initialized")

            self.ai_available = bool(self.openai_client or self.anthropic_client)

            if not self.ai_available:
                logger.warning("⚠️ No AI clients available - will use fallback mode")

        except Exception as e:
            logger.error(f"❌ Failed to initialize AI clients: {e}")
            self.ai_available = False

    async def analyze_query(self, user_query: str, portfolio_value: float = 10000) -> Dict[str, Any]:
        """
        Analyze trading query using real AI or honest fallback.

        Args:
            user_query: User's trading question
            portfolio_value: Current portfolio value

        Returns:
            Comprehensive trading analysis or honest fallback response
        """
        start_time = time.time()

        if self.ai_available:
            try:
                # Try real AI analysis
                ai_response = await self._get_ai_analysis(user_query, portfolio_value)

                if ai_response.success:
                    # Parse and structure the AI response
                    return self._structure_ai_response(ai_response, user_query, portfolio_value)
                else:
                    logger.warning(f"AI analysis failed: {ai_response.error}")

            except Exception as e:
                logger.error(f"AI analysis error: {e}")

        # Fallback to honest non-AI response
        return self._create_honest_fallback(user_query, portfolio_value, start_time)

    async def _get_ai_analysis(self, query: str, portfolio_value: float) -> AIResponse:
        """Get analysis from available AI service"""
        start_time = time.time()

        # Try Anthropic Claude first (generally better for financial analysis)
        if self.anthropic_client:
            try:
                response = await self._analyze_with_claude(query, portfolio_value)
                return AIResponse(
                    success=True,
                    content=response,
                    source="anthropic",
                    processing_time_ms=int((time.time() - start_time) * 1000)
                )
            except Exception as e:
                logger.warning(f"Claude analysis failed: {e}")

        # Fallback to OpenAI
        if self.openai_client:
            try:
                response = await self._analyze_with_openai(query, portfolio_value)
                return AIResponse(
                    success=True,
                    content=response,
                    source="openai",
                    processing_time_ms=int((time.time() - start_time) * 1000)
                )
            except Exception as e:
                logger.warning(f"OpenAI analysis failed: {e}")

        return AIResponse(
            success=False,
            content={},
            source="none",
            processing_time_ms=int((time.time() - start_time) * 1000),
            error="No AI services available"
        )

    async def _analyze_with_claude(self, query: str, portfolio_value: float) -> Dict[str, Any]:
        """Analyze using Anthropic Claude"""

        system_prompt = """You are SuperNova AI, an expert financial advisor with deep market knowledge.

Provide comprehensive, actionable trading advice in JSON format. Consider:
- Current market conditions and trends
- Risk management principles
- Portfolio diversification
- Technical and fundamental analysis
- Macroeconomic factors

Always provide specific, personalized advice based on the user's query and portfolio size."""

        user_prompt = f"""
Analyze this trading query and provide detailed advice:

Query: {query}
Portfolio Value: ${portfolio_value:,.2f}

Please provide your analysis in the following JSON structure:
{{
    "action": "BUY/SELL/HOLD",
    "confidence": 0.85,
    "symbol": "SYMBOL",
    "asset_class": "stocks/crypto/bonds/etc",
    "entry_price": 150.0,
    "target_price": 165.0,
    "stop_loss": 140.0,
    "position_size_percent": 5.0,
    "probability_of_success": 0.7,
    "expected_return": 10.0,
    "max_drawdown_risk": 15.0,
    "holding_period": "3-6 months",
    "rationale": "Detailed reasoning for recommendation",
    "key_factors": ["factor1", "factor2", "factor3"],
    "risk_warnings": ["risk1", "risk2"],
    "market_context": "Current market analysis",
    "personalized_notes": "Specific advice for this portfolio size"
}}

Provide only valid JSON, no markdown or extra text.
"""

        message = await self.anthropic_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            temperature=0.3,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}]
        )

        response_text = message.content[0].text
        return json.loads(response_text)

    async def _analyze_with_openai(self, query: str, portfolio_value: float) -> Dict[str, Any]:
        """Analyze using OpenAI GPT"""

        system_prompt = """You are SuperNova AI, an expert financial advisor. Provide comprehensive trading advice in JSON format only. Consider current market conditions, risk management, and portfolio optimization."""

        user_prompt = f"""
Trading Query: {query}
Portfolio Value: ${portfolio_value:,.2f}

Provide analysis in JSON format with these fields:
action, confidence, symbol, asset_class, entry_price, target_price, stop_loss, position_size_percent, probability_of_success, expected_return, max_drawdown_risk, holding_period, rationale, key_factors, risk_warnings, market_context, personalized_notes

Return only valid JSON.
"""

        response = await self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=1500,
            temperature=0.3
        )

        response_text = response.choices[0].message.content
        return json.loads(response_text)

    def _structure_ai_response(self, ai_response: AIResponse, query: str, portfolio_value: float) -> Dict[str, Any]:
        """Structure AI response into standard format"""

        ai_content = ai_response.content

        return {
            "action": ai_content.get("action", "HOLD"),
            "confidence": ai_content.get("confidence", 0.5),
            "symbol": ai_content.get("symbol", ""),
            "asset_class": ai_content.get("asset_class", "unknown"),
            "entry_price": ai_content.get("entry_price", 0.0),
            "target_price": ai_content.get("target_price", 0.0),
            "stop_loss": ai_content.get("stop_loss", 0.0),
            "position_size_percent": ai_content.get("position_size_percent", 0.0),
            "probability_of_success": ai_content.get("probability_of_success", 0.5),
            "expected_return": ai_content.get("expected_return", 0.0),
            "max_drawdown_risk": ai_content.get("max_drawdown_risk", 0.0),
            "holding_period": ai_content.get("holding_period", "unknown"),
            "rationale": ai_content.get("rationale", "AI analysis provided"),
            "key_factors": ai_content.get("key_factors", []),
            "risk_warnings": ai_content.get("risk_warnings", []),
            "market_context": ai_content.get("market_context", ""),
            "timestamp": datetime.now().isoformat(),
            "analysis_duration_ms": ai_response.processing_time_ms,
            "source": f"real_ai_{ai_response.source}",
            "ai_powered": True,
            "personalized_notes": ai_content.get("personalized_notes", ""),
            "query_analyzed": query,
            "portfolio_context": f"${portfolio_value:,.2f} portfolio"
        }

    def _create_honest_fallback(self, query: str, portfolio_value: float, start_time: float) -> Dict[str, Any]:
        """Create honest fallback response when AI is not available"""

        processing_time = int((time.time() - start_time) * 1000)

        return {
            "action": "HOLD",
            "confidence": 0.0,
            "symbol": "",
            "asset_class": "general",
            "entry_price": 0.0,
            "target_price": 0.0,
            "stop_loss": 0.0,
            "position_size_percent": 0.0,
            "probability_of_success": 0.0,
            "expected_return": 0.0,
            "max_drawdown_risk": 0.0,
            "holding_period": "unknown",
            "rationale": "⚠️ AI Analysis Not Available - No valid API keys configured for OpenAI or Anthropic. This is an honest fallback response, not AI-generated advice. Please configure AI services for real trading analysis.",
            "key_factors": [
                "AI services not configured",
                "Fallback response active",
                "No real-time analysis available"
            ],
            "risk_warnings": [
                "❌ This is NOT AI-generated advice",
                "❌ No real market analysis performed",
                "❌ Configure AI services for actual recommendations",
                "❌ Do not trade based on this fallback response"
            ],
            "market_context": "Unable to analyze current market conditions - AI services not available",
            "timestamp": datetime.now().isoformat(),
            "analysis_duration_ms": processing_time,
            "source": "honest_fallback",
            "ai_powered": False,
            "personalized_notes": f"Your query '{query}' requires AI analysis. Please set OPENAI_API_KEY or ANTHROPIC_API_KEY environment variables to enable real AI-powered recommendations.",
            "query_analyzed": query,
            "portfolio_context": f"${portfolio_value:,.2f} portfolio",
            "configuration_needed": {
                "openai_key": "Set OPENAI_API_KEY environment variable",
                "anthropic_key": "Set ANTHROPIC_API_KEY environment variable",
                "status": "No AI services configured"
            }
        }

    def get_ai_status(self) -> Dict[str, Any]:
        """Get current AI service status"""
        return {
            "ai_available": self.ai_available,
            "openai_available": bool(self.openai_client),
            "anthropic_available": bool(self.anthropic_client),
            "finrobot_available": self.config.has_openai_config(),
            "services": {
                "openai": "configured" if self.openai_client else "not_configured",
                "anthropic": "configured" if self.anthropic_client else "not_configured"
            },
            "recommendations": {
                "configure_openai": "Set OPENAI_API_KEY environment variable",
                "configure_anthropic": "Set ANTHROPIC_API_KEY environment variable"
            } if not self.ai_available else {}
        }


# Global instance
_supernova_ai = None

def get_supernova_ai() -> SuperNovaAI:
    """Get global SuperNova AI instance"""
    global _supernova_ai
    if _supernova_ai is None:
        _supernova_ai = SuperNovaAI()
    return _supernova_ai