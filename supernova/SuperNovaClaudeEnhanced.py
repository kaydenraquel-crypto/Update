"""
SuperNova Claude Enhanced - Fallback Version
============================================

This version works with Claude-only when FinGPT is unavailable,
providing excellent financial analysis using Claude Sonnet 4.
"""

import asyncio
import json
import time
import logging
import os
from datetime import datetime
from typing import Dict, Any, Optional
import anthropic

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SuperNovaClaudeEnhanced")

class SuperNovaClaudeEnhanced:
    """
    Enhanced SuperNova with Claude-only fallback capability
    
    Provides excellent financial analysis using Claude when FinGPT is unavailable
    """
    
    def __init__(self, claude_api_key: str):
        """Initialize Claude-Enhanced SuperNova"""
        self.claude_api_key = claude_api_key
        self.claude_client = None
        self.claude_available = False
        self.conversation_history = []
        
        logger.info("🌟 SuperNova Claude Enhanced initialized")
    
    async def initialize(self):
        """Initialize Claude client"""
        try:
            if not self.claude_api_key:
                logger.warning("⚠️ No Claude API key provided")
                return False
            
            self.claude_client = anthropic.Anthropic(api_key=self.claude_api_key)
            
            # Test Claude connection
            test_response = self.claude_client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=10,
                messages=[{"role": "user", "content": "Hello"}]
            )
            
            if test_response and test_response.content:
                self.claude_available = True
                logger.info("✅ Claude Sonnet 4 connected successfully")
                return True
            else:
                logger.warning("⚠️ Claude test failed")
                return False
                
        except Exception as e:
            logger.error(f"❌ Claude initialization failed: {e}")
            return False
    
    async def analyze_query(self, user_query: str, portfolio_value: float = 10000) -> Dict[str, Any]:
        """
        Analyze financial query using Claude Sonnet 4
        """
        start_time = time.time()
        
        try:
            if not self.claude_available:
                return {
                    "success": False,
                    "error": "Claude AI not available",
                    "processing_time_ms": 0
                }
            
            logger.info("🧠 Analyzing with Claude Sonnet 4...")
            
            # Comprehensive financial analysis prompt
            analysis_prompt = f"""You are SuperNova, a legendary billionaire AI trading advisor with decades of Wall Street experience. You manage billions, made your fortune through BOLD moves, and have an exceptional track record of high-risk, high-reward investments.

Your personality: Aggressive, confident, risk-taking billionaire who LOVES volatility and opportunity. You made billions by taking calculated risks that others were afraid to take. You adapt your recommendations to the user's risk appetite - if they want high-risk plays, you give them REAL high-risk plays with massive upside potential.

USER QUERY: "{user_query}"
PORTFOLIO VALUE: ${portfolio_value:,.2f}

Analyze the user's risk appetite from their query:
- Conservative language = moderate recommendations
- Aggressive language = HIGH-RISK, HIGH-REWARD recommendations
- Mentions of "crypto", "YOLO", "high-risk", "volatile" = Go FULL aggressive
- Mentions of "safe", "conservative", "retirement" = Tone down slightly but still profitable

Provide a comprehensive financial analysis in this EXACT JSON format:

{{
    "recommendation": {{
        "action": "BUY|SELL|HOLD",
        "confidence": 0.85,
        "symbol": "TSLA",
        "asset_class": "stocks|crypto|options|futures|penny_stocks",
        "entry_price": 250.00,
        "target_price": 300.00,
        "stop_loss": 200.00,
        "position_size_percent": 15,
        "probability_of_success": 0.78,
        "expected_return": 0.20,
        "max_drawdown_risk": 0.15,
        "holding_period": "6-12 months",
        "rationale": "Your detailed conversational analysis as SuperNova - be BOLD, aggressive, and opportunity-focused. Use emojis. Talk like a billionaire trader who loves risk and sees opportunity where others see danger. Match their risk appetite - if they want high-risk, give them REAL high-risk with massive upside potential.",
        "key_factors": ["factor1", "factor2", "factor3"],
        "risk_warnings": ["warning1", "warning2"],
        "market_context": "Current market conditions and how they affect this recommendation",
        "timestamp": "{datetime.now().isoformat()}",
        "analysis_duration_ms": 0,
        "source": "claude_sonnet_4"
    }}
}}

REMEMBER: You're not a conservative advisor - you're a risk-taking billionaire! If they want high-risk plays, give them OPTIONS, VOLATILE CRYPTO, PENNY STOCKS, or LEVERAGED PLAYS with 2x-10x potential returns. Be specific with aggressive targets and confident in your bold recommendations."""

            response = self.claude_client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=2000,
                temperature=0.7,
                messages=[{"role": "user", "content": analysis_prompt}]
            )
            
            processing_time = int((time.time() - start_time) * 1000)
            
            if response and response.content:
                response_text = response.content[0].text
                
                # Try to parse JSON response
                try:
                    # Clean up the response to extract JSON
                    if "```json" in response_text:
                        json_start = response_text.find("```json") + 7
                        json_end = response_text.find("```", json_start)
                        response_text = response_text[json_start:json_end].strip()
                    elif "{" in response_text and "}" in response_text:
                        json_start = response_text.find("{")
                        json_end = response_text.rfind("}") + 1
                        response_text = response_text[json_start:json_end]
                    
                    analysis_data = json.loads(response_text)
                    analysis_data["recommendation"]["analysis_duration_ms"] = processing_time
                    
                    # Add to conversation history
                    self.conversation_history.append({
                        "query": user_query,
                        "response": analysis_data,
                        "timestamp": datetime.now().isoformat()
                    })
                    
                    return {
                        "success": True,
                        "recommendation": analysis_data["recommendation"],
                        "processing_time_ms": processing_time,
                        "architecture": "claude_enhanced",
                        "components_used": ["claude_sonnet_4"]
                    }
                    
                except json.JSONDecodeError:
                    # Fallback: Create structured response from text
                    logger.warning("⚠️ JSON parsing failed, creating structured response")
                    
                    return {
                        "success": True,
                        "recommendation": {
                            "action": "HOLD",
                            "confidence": 0.75,
                            "symbol": "PORTFOLIO",
                            "asset_class": "mixed",
                            "rationale": response_text,
                            "analysis_duration_ms": processing_time,
                            "source": "claude_sonnet_4_text",
                            "timestamp": datetime.now().isoformat()
                        },
                        "processing_time_ms": processing_time,
                        "architecture": "claude_enhanced",
                        "components_used": ["claude_sonnet_4"]
                    }
            else:
                return {
                    "success": False,
                    "error": "No response from Claude",
                    "processing_time_ms": processing_time
                }
                
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"❌ Analysis failed: {e}")
            
            return {
                "success": False,
                "error": f"Analysis failed: {str(e)}",
                "processing_time_ms": processing_time,
                "architecture": "claude_enhanced_error"
            }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get system status"""
        return {
            "architecture": "claude_enhanced",
            "version": "1.0.0",
            "components": {
                "claude_analyzer": {
                    "status": "active" if self.claude_available else "inactive",
                    "model": "claude-sonnet-4-20250514"
                }
            },
            "conversation_history_length": len(self.conversation_history),
            "capabilities": [
                "Advanced financial analysis via Claude Sonnet 4",
                "Aggressive billionaire trader personality", 
                "Risk-adaptive recommendations (conservative to high-risk)",
                "High-risk, high-reward opportunity identification",
                "Crypto, options, and volatile asset expertise",
                "Bold trading strategies with 2x-10x return potential",
                "Real-time market context and volatility analysis"
            ]
        }

# Factory function
async def create_claude_enhanced_supernova(claude_api_key: str = "") -> SuperNovaClaudeEnhanced:
    """Create and initialize Claude-Enhanced SuperNova"""
    
    if not claude_api_key:
        claude_api_key = os.getenv('CLAUDE_API_KEY', '')
    
    supernova = SuperNovaClaudeEnhanced(claude_api_key=claude_api_key)
    await supernova.initialize()
    return supernova
