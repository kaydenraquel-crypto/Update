import os
import json
import asyncio
import logging
import time
from datetime import datetime
from typing import Dict, Any, Optional

# Load .env defensively (in case this module is imported outside main entry)
try:
    from dotenv import load_dotenv, find_dotenv
    load_dotenv(find_dotenv(usecwd=True), override=False)
except Exception:
    pass

logger = logging.getLogger(__name__)

# Try to import OpenAI directly
try:
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except Exception as e:
    OpenAI = None
    OPENAI_AVAILABLE = False
    logger.warning(f"OpenAI not available: {e}")

# Try to import FinRobot as proper package first, then from local installation
try:
    from finrobot.agents.workflow import SingleAssistant
    FINROBOT_AVAILABLE = True
    logger.info("Using FinRobot from installed package")
except ImportError:
    # Fallback to local FinRobot installation for backward compatibility
    try:
        import sys
        finrobot_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "FinRobot-master")
        if os.path.exists(finrobot_path) and finrobot_path not in sys.path:
            sys.path.insert(0, finrobot_path)
        from finrobot.agents.workflow import SingleAssistant
        FINROBOT_AVAILABLE = True
        logger.info("Using FinRobot from local installation")
    except ImportError as e2:
        SingleAssistant = None
        FINROBOT_AVAILABLE = False
        logger.info(f"FinRobot not available, using direct OpenAI integration: {e2}")


class FinRobotLocalProvider:
    """
    Local FinRobot analysis provider with fallback to direct OpenAI.

    Uses FinRobot's SingleAssistant if available, otherwise uses direct OpenAI
    to provide financial analysis compatible with SuperNova's schema.
    """

    def __init__(self):
        # Get OpenAI API key
        openai_key = os.getenv("OPENAI_API_KEY", "").strip().strip('"').strip("'")
        if not openai_key:
            # Attempt to load again if not present
            try:
                from dotenv import load_dotenv, find_dotenv
                load_dotenv(find_dotenv(usecwd=True), override=False)
                openai_key = os.getenv("OPENAI_API_KEY", "").strip().strip('"').strip("'")
            except Exception:
                pass
        
        self.openai_key = openai_key
        self.model_name = os.getenv("FINROBOT_LLM_MODEL", "gpt-4o-mini")
        
        # Initialize OpenAI client for direct use
        self.openai_client = None
        if OPENAI_AVAILABLE and openai_key:
            try:
                self.openai_client = OpenAI(api_key=openai_key)
            except Exception as e:
                logger.error(f"Failed to initialize OpenAI client: {e}")
        
        # Use secure configuration management
        from .FinRobotConfig import get_finrobot_config
        config_manager = get_finrobot_config()

        self.llm_config = config_manager.get_llm_config()
        self.config_manager = config_manager

        # Determine availability: either FinRobot or direct OpenAI
        self.finrobot_available = FINROBOT_AVAILABLE and config_manager.has_openai_config()
        self.openai_available = self.openai_client is not None
        self.available = self.finrobot_available or self.openai_available

        if self.available:
            method = "FinRobot" if self.finrobot_available else "Direct OpenAI"
            logger.info(f"FinRobotProvider initialized using {method}")

            # Register FinRobot API keys if using FinRobot
            if self.finrobot_available:
                config_manager.register_finrobot_keys()

        # Log any configuration warnings
        warnings = config_manager.validate_config()
        for warning in warnings:
            logger.warning(warning)

    async def analyze(self, user_query: str, portfolio_value: float = 10000) -> Dict[str, Any]:
        """Analyze financial query using FinRobot or direct OpenAI"""
        start_time = time.time()
        
        if not self.available:
            # Return a graceful fallback result
            return {
                "action": "HOLD",
                "confidence": 0.0,
                "symbol": "",
                "asset_class": "stocks",
                "entry_price": 0.0,
                "target_price": 0.0,
                "stop_loss": 0.0,
                "position_size_percent": 0.0,
                "probability_of_success": 0.0,
                "expected_return": 0.0,
                "max_drawdown_risk": 0.0,
                "holding_period": "",
                "rationale": "FinRobot not available (missing package or OPENAI_API_KEY)",
                "key_factors": [],
                "risk_warnings": [],
                "market_context": "",
                "timestamp": datetime.now().isoformat(),
                "analysis_duration_ms": 0,
                "source": "finrobot_unavailable",
            }

        # Try FinRobot first if available, then fallback to direct OpenAI
        if self.finrobot_available:
            try:
                result = await self._analyze_with_finrobot(user_query, portfolio_value)
                result["source"] = "finrobot_agent"
                return result
            except Exception as e:
                logger.warning(f"FinRobot analysis failed, trying direct OpenAI: {e}")
        
        # Use direct OpenAI
        if self.openai_available:
            try:
                result = await self._analyze_with_openai(user_query, portfolio_value)
                result["source"] = "finrobot_openai"
                result["analysis_duration_ms"] = int((time.time() - start_time) * 1000)
                return result
            except Exception as e:
                logger.error(f"Direct OpenAI analysis failed: {e}")
        
        # If all methods fail, return error result
        return {
            "action": "HOLD",
            "confidence": 0.0,
            "symbol": "",
            "asset_class": "stocks",
            "entry_price": 0.0,
            "target_price": 0.0,
            "stop_loss": 0.0,
            "position_size_percent": 0.0,
            "probability_of_success": 0.0,
            "expected_return": 0.0,
            "max_drawdown_risk": 0.0,
            "holding_period": "",
            "rationale": "Analysis failed - check logs for details",
            "key_factors": [],
            "risk_warnings": [],
            "market_context": "",
            "timestamp": datetime.now().isoformat(),
            "analysis_duration_ms": int((time.time() - start_time) * 1000),
            "source": "finrobot_error",
        }
    
    async def _analyze_with_finrobot(self, user_query: str, portfolio_value: float) -> Dict[str, Any]:
        """Analyze using FinRobot's SingleAssistant"""
        # Create agent config for financial analysis
        agent_config = {
            "name": "Financial_Analyst",
            "profile": "You are an expert financial analyst specializing in market analysis and investment recommendations."
        }

        # Create agent
        assistant = SingleAssistant(
            agent_config=agent_config,
            llm_config=self.llm_config,
            human_input_mode="NEVER",
            max_consecutive_auto_reply=3,
        )

        prompt = f"""
        You are a financial analysis agent. Analyze the user query and return ONLY valid JSON with these fields:
        action, confidence, symbol, asset_class, entry_price, target_price, stop_loss,
        position_size_percent, probability_of_success, expected_return, max_drawdown_risk,
        holding_period, rationale, key_factors, risk_warnings, market_context, timestamp.

        User Query: {user_query}
        Portfolio Value: {portfolio_value}

        CRITICAL: Return only JSON, no code blocks, no explanations. Just the raw JSON object.
        """

        # Run agent (FinRobot/autogen is synchronous-style). Wrap in thread if needed.
        try:
            raw = await asyncio.to_thread(assistant.chat, prompt)

            # Handle different response types
            if hasattr(raw, 'content'):
                raw_text = raw.content
            elif isinstance(raw, dict):
                raw_text = str(raw)
            elif isinstance(raw, str):
                raw_text = raw
            else:
                raw_text = str(raw) if raw else ""

            logger.info(f"FinRobot raw response type: {type(raw)}")
            logger.info(f"FinRobot raw response (first 200 chars): {str(raw_text)[:200]}")

            if not raw_text or raw_text.strip() == "":
                raise Exception("Empty response from FinRobot agent")

            return self._parse_analysis_response(raw_text.strip())

        except Exception as e:
            logger.error(f"FinRobot agent execution failed: {e}")
            raise
    
    async def _analyze_with_openai(self, user_query: str, portfolio_value: float) -> Dict[str, Any]:
        """Analyze using direct OpenAI API with financial prompting"""
        
        system_prompt = """You are FinRobot, an expert financial analysis AI. You provide comprehensive investment analysis and recommendations.

Always respond with valid JSON in this exact format:
{
    "action": "BUY/SELL/HOLD",
    "confidence": 0.8,
    "symbol": "STOCK_SYMBOL",
    "asset_class": "stocks/bonds/crypto/etc",
    "entry_price": 150.0,
    "target_price": 165.0,
    "stop_loss": 140.0,
    "position_size_percent": 5.0,
    "probability_of_success": 0.7,
    "expected_return": 10.0,
    "max_drawdown_risk": 15.0,
    "holding_period": "3-6 months",
    "rationale": "Detailed analysis and reasoning",
    "key_factors": ["factor1", "factor2", "factor3"],
    "risk_warnings": ["risk1", "risk2"],
    "market_context": "Current market conditions analysis"
}"""

        user_prompt = f"""Analyze this financial query and provide investment recommendations:

Query: {user_query}
Portfolio Value: ${portfolio_value:,.2f}

Provide comprehensive analysis including market conditions, risk assessment, and specific actionable recommendations. Response must be valid JSON only."""

        # Make OpenAI API call
        response = await asyncio.to_thread(
            self.openai_client.chat.completions.create,
            model=self.model_name,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=1500,
            temperature=self.llm_config["temperature"]
        )
        
        raw = response.choices[0].message.content
        return self._parse_analysis_response(raw)
    
    def _parse_analysis_response(self, raw: str) -> Dict[str, Any]:
        """Parse the analysis response from either FinRobot or OpenAI"""
        # Try to parse JSON. If agents add code fences, strip them.
        try:
            text = raw.strip()
            logger.info(f"Raw response to parse: {text[:200]}...")

            if "```" in text:
                # Extract JSON inside code fences if present
                fence = "```json" if "```json" in text else "```"
                start = text.find(fence)
                if start >= 0:
                    start = start + len(fence)
                    end = text.find("```", start)
                    if end > start:
                        text = text[start:end].strip()
                        logger.info(f"Extracted JSON from fences: {text[:200]}...")

            # Try to parse JSON
            rec = json.loads(text)
            logger.info("✅ Successfully parsed JSON from FinRobot")
        except json.JSONDecodeError as e:
            logger.error(f"❌ JSON parsing failed: {e}")
            logger.error(f"Raw text: {text[:500]}")
            # Fallback if the agent returns non-JSON
            rec = {
                "action": "HOLD",
                "confidence": 0.5,
                "symbol": "",
                "asset_class": "stocks",
                "entry_price": 0.0,
                "target_price": 0.0,
                "stop_loss": 0.0,
                "position_size_percent": 0.0,
                "probability_of_success": 0.5,
                "expected_return": 0.0,
                "max_drawdown_risk": 0.0,
                "holding_period": "",
                "rationale": text,  # Use the raw text as rationale
                "key_factors": [],
                "risk_warnings": ["Analysis parsing failed"],
                "market_context": "",
                "timestamp": datetime.now().isoformat(),
            }
        except Exception as e:
            logger.error(f"❌ General parsing error: {e}")
            # Fallback if the agent returns non-JSON
            rec = {
                "action": "HOLD",
                "confidence": 0.5,
                "symbol": "",
                "asset_class": "stocks",
                "entry_price": 0.0,
                "target_price": 0.0,
                "stop_loss": 0.0,
                "position_size_percent": 0.0,
                "probability_of_success": 0.5,
                "expected_return": 0.0,
                "max_drawdown_risk": 0.0,
                "holding_period": "",
                "rationale": raw,
                "key_factors": [],
                "risk_warnings": ["Analysis parsing failed"],
                "market_context": "",
                "timestamp": datetime.now().isoformat(),
            }

        # Normalize to SuperNova schema
        return {
            "action": rec.get("action", "HOLD"),
            "confidence": rec.get("confidence", 0.0),
            "symbol": rec.get("symbol", ""),
            "asset_class": rec.get("asset_class", "stocks"),
            "entry_price": rec.get("entry_price", 0.0),
            "target_price": rec.get("target_price", 0.0),
            "stop_loss": rec.get("stop_loss", 0.0),
            "position_size_percent": rec.get("position_size_percent", 0.0),
            "probability_of_success": rec.get("probability_of_success", 0.0),
            "expected_return": rec.get("expected_return", 0.0),
            "max_drawdown_risk": rec.get("max_drawdown_risk", 0.0),
            "holding_period": rec.get("holding_period", ""),
            "rationale": rec.get("rationale", ""),
            "key_factors": rec.get("key_factors", []),
            "risk_warnings": rec.get("risk_warnings", []),
            "market_context": rec.get("market_context", ""),
            "timestamp": rec.get("timestamp") or datetime.now().isoformat(),
            "analysis_duration_ms": rec.get("analysis_duration_ms", 0),
        }

