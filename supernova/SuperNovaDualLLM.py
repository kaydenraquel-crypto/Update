"""
SuperNova Dual-LLM Architecture
===============================

This module implements a sophisticated dual-LLM pipeline:
User Input → General LLM → FinGPT (Financial Expert) → General LLM → User Response

Architecture:
1. Query Preprocessor LLM: Interprets user intent and formats queries for FinGPT
2. FinGPT Core: Deep financial analysis and domain expertise
3. Response Formatter LLM: Polishes FinGPT output for natural conversation

Benefits:
- Natural language understanding and generation
- Deep financial expertise
- Better context preservation
- More conversational responses
"""

import asyncio
import json
import time
import logging
from datetime import datetime
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SuperNovaDualLLM")

class LLMProvider(Enum):
    """Available LLM providers for the dual architecture"""
    OPENAI_GPT4 = "openai_gpt4"
    ANTHROPIC_CLAUDE = "anthropic_claude"
    OLLAMA_LOCAL = "ollama_local"
    HUGGINGFACE_LOCAL = "huggingface_local"

@dataclass
class LLMConfig:
    """Configuration for each LLM in the pipeline"""
    provider: LLMProvider
    model_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 2000
    temperature: float = 0.7

@dataclass
class FinancialContext:
    """Financial context for better analysis"""
    user_portfolio_value: float = 10000
    risk_tolerance: str = "moderate"
    investment_goals: List[str] = None
    time_horizon: str = "medium"
    current_market_conditions: str = "neutral"

class SuperNovaOrchestrator:
    """
    Advanced SuperNova with Dual-LLM Architecture
    
    Flow: User → Preprocessor LLM → FinGPT → Formatter LLM → User
    """
    
    def __init__(self, 
                 preprocessor_config: LLMConfig,
                 formatter_config: LLMConfig,
                 use_local_llms: bool = True):
        """
        Initialize the dual-LLM SuperNova system
        
        Args:
            preprocessor_config: Configuration for query preprocessing LLM
            formatter_config: Configuration for response formatting LLM
            use_local_llms: Whether to use local LLMs (recommended for privacy)
        """
        self.preprocessor_config = preprocessor_config
        self.formatter_config = formatter_config
        self.use_local_llms = use_local_llms
        
        # Initialize components
        self.preprocessor_llm = None
        self.formatter_llm = None
        self.fingpt_core = None
        
        # Context management
        self.conversation_history = []
        self.financial_context = FinancialContext()
        
        logger.info("🌟 SuperNova Dual-LLM Orchestrator initialized")
        
    async def initialize_llms(self):
        """Initialize all LLM components"""
        try:
            # Initialize preprocessor LLM
            self.preprocessor_llm = await self._create_llm_client(self.preprocessor_config)
            logger.info("✅ Preprocessor LLM initialized")
            
            # Initialize formatter LLM
            self.formatter_llm = await self._create_llm_client(self.formatter_config)
            logger.info("✅ Response Formatter LLM initialized")
            
            # Initialize FinGPT core (from existing SuperNova)
            from SuperNovaAdvisor import SuperNovaAdvisor
            self.fingpt_core = SuperNovaAdvisor()
            logger.info("✅ FinGPT Financial Core initialized")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize LLMs: {e}")
            return False
    
    async def _create_llm_client(self, config: LLMConfig):
        """Create LLM client based on configuration"""
        
        if config.provider == LLMProvider.OLLAMA_LOCAL:
            # Use local Ollama (recommended for privacy)
            return await self._create_ollama_client(config)
        elif config.provider == LLMProvider.OPENAI_GPT4:
            return await self._create_openai_client(config)
        elif config.provider == LLMProvider.ANTHROPIC_CLAUDE:
            return await self._create_claude_client(config)
        elif config.provider == LLMProvider.HUGGINGFACE_LOCAL:
            return await self._create_huggingface_client(config)
        else:
            raise ValueError(f"Unsupported LLM provider: {config.provider}")
    
    async def _create_ollama_client(self, config: LLMConfig):
        """Create local Ollama client (privacy-focused)"""
        try:
            import ollama
            
            # Test connection
            response = ollama.chat(
                model=config.model_name,
                messages=[{"role": "user", "content": "Test connection"}],
                options={"num_predict": 10}
            )
            
            logger.info(f"✅ Ollama client connected: {config.model_name}")
            return {
                "client": ollama,
                "model": config.model_name,
                "config": config
            }
            
        except ImportError:
            logger.warning("⚠️ Ollama not installed. Run: pip install ollama")
            return await self._create_fallback_llm()
        except Exception as e:
            logger.warning(f"⚠️ Ollama connection failed: {e}")
            return await self._create_fallback_llm()
    
    async def _create_openai_client(self, config: LLMConfig):
        """Create OpenAI GPT client"""
        try:
            import openai
            
            client = openai.AsyncOpenAI(api_key=config.api_key)
            
            logger.info(f"✅ OpenAI client connected: {config.model_name}")
            return {
                "client": client,
                "model": config.model_name,
                "config": config
            }
            
        except ImportError:
            logger.warning("⚠️ OpenAI package not installed. Run: pip install openai")
            return await self._create_fallback_llm()
        except Exception as e:
            logger.warning(f"⚠️ OpenAI connection failed: {e}")
            return await self._create_fallback_llm()
    
    async def _create_claude_client(self, config: LLMConfig):
        """Create Anthropic Claude client"""
        try:
            import anthropic
            
            client = anthropic.AsyncAnthropic(api_key=config.api_key)
            
            logger.info(f"✅ Claude client connected: {config.model_name}")
            return {
                "client": client,
                "model": config.model_name,
                "config": config
            }
            
        except ImportError:
            logger.warning("⚠️ Anthropic package not installed. Run: pip install anthropic")
            return await self._create_fallback_llm()
        except Exception as e:
            logger.warning(f"⚠️ Claude connection failed: {e}")
            return await self._create_fallback_llm()
    
    async def _create_huggingface_client(self, config: LLMConfig):
        """Create local HuggingFace model client"""
        try:
            from transformers import pipeline
            
            # Create text generation pipeline
            generator = pipeline(
                "text-generation",
                model=config.model_name,
                device_map="auto" if hasattr('torch', 'cuda') and torch.cuda.is_available() else None
            )
            
            logger.info(f"✅ HuggingFace local model loaded: {config.model_name}")
            return {
                "client": generator,
                "model": config.model_name,
                "config": config
            }
            
        except ImportError:
            logger.warning("⚠️ Transformers not installed. Run: pip install transformers torch")
            return await self._create_fallback_llm()
        except Exception as e:
            logger.warning(f"⚠️ HuggingFace model loading failed: {e}")
            return await self._create_fallback_llm()
    
    async def _create_fallback_llm(self):
        """Create a fallback LLM (simplified local processing)"""
        logger.info("🔄 Using fallback LLM (rule-based processing)")
        return {
            "client": "fallback",
            "model": "rule_based",
            "config": None
        }
    
    async def process_user_query(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Main processing pipeline: User → LLM → FinGPT → LLM → Response
        
        Args:
            user_input: Raw user query
            context: Additional context (portfolio value, preferences, etc.)
            
        Returns:
            Processed response with recommendation and metadata
        """
        start_time = time.time()
        
        try:
            # Update financial context if provided
            if context:
                self._update_financial_context(context)
            
            # Step 1: Preprocess user query with first LLM
            logger.info("🔄 Step 1: Preprocessing user query...")
            preprocessed_query = await self._preprocess_query(user_input)
            
            # Step 2: Get financial analysis from FinGPT
            logger.info("🔄 Step 2: Analyzing with FinGPT...")
            fingpt_response = await self._query_fingpt(preprocessed_query)
            
            # Step 3: Format response with second LLM
            logger.info("🔄 Step 3: Formatting response...")
            final_response = await self._format_response(fingpt_response, user_input)
            
            # Calculate processing time
            processing_time = int((time.time() - start_time) * 1000)
            
            # Store in conversation history
            self.conversation_history.append({
                "user_input": user_input,
                "response": final_response,
                "timestamp": datetime.now().isoformat(),
                "processing_time_ms": processing_time
            })
            
            logger.info(f"✅ Dual-LLM processing completed in {processing_time}ms")
            
            return {
                "success": True,
                "recommendation": final_response,
                "processing_time_ms": processing_time,
                "architecture": "dual_llm",
                "components_used": ["preprocessor_llm", "fingpt_core", "formatter_llm"]
            }
            
        except Exception as e:
            logger.error(f"❌ Dual-LLM processing failed: {e}")
            return {
                "success": False,
                "error": f"Processing failed: {str(e)}",
                "processing_time_ms": int((time.time() - start_time) * 1000)
            }
    
    async def _preprocess_query(self, user_input: str) -> Dict[str, Any]:
        """Step 1: Preprocess user query with LLM to understand intent"""
        
        preprocessing_prompt = f"""
        You are a financial query preprocessor. Your job is to:
        1. Extract the user's financial intent and goals
        2. Identify key financial concepts mentioned
        3. Determine what type of analysis is needed
        4. Format the query for a financial expert system
        
        User Query: "{user_input}"
        
        Current Context:
        - Portfolio Value: ${self.financial_context.user_portfolio_value:,.2f}
        - Risk Tolerance: {self.financial_context.risk_tolerance}
        - Time Horizon: {self.financial_context.time_horizon}
        
        Please provide a structured analysis in this format:
        {{
            "intent": "trading_advice|market_analysis|portfolio_review|general_question",
            "symbols_mentioned": ["SYMBOL1", "SYMBOL2"],
            "analysis_type": "technical|fundamental|sentiment|mixed",
            "urgency": "immediate|short_term|long_term",
            "risk_level": "conservative|moderate|aggressive",
            "formatted_query": "Clear, specific query for financial analysis",
            "context_needed": ["price_data", "news", "technical_indicators"]
        }}
        """
        
        try:
            if self.preprocessor_llm["client"] == "fallback":
                # Fallback: Simple rule-based preprocessing
                return self._fallback_preprocess(user_input)
            
            # Use actual LLM for preprocessing
            response = await self._call_llm(self.preprocessor_llm, preprocessing_prompt)
            
            # Parse LLM response
            try:
                parsed_response = json.loads(response)
                return parsed_response
            except json.JSONDecodeError:
                # Fallback if LLM doesn't return valid JSON
                return self._fallback_preprocess(user_input)
                
        except Exception as e:
            logger.warning(f"⚠️ Preprocessing failed, using fallback: {e}")
            return self._fallback_preprocess(user_input)
    
    def _fallback_preprocess(self, user_input: str) -> Dict[str, Any]:
        """Fallback preprocessing using simple rules"""
        user_lower = user_input.lower()
        
        # Extract intent
        intent = "general_question"
        if any(word in user_lower for word in ["buy", "sell", "trade", "invest"]):
            intent = "trading_advice"
        elif any(word in user_lower for word in ["analysis", "analyze", "opinion"]):
            intent = "market_analysis"
        elif any(word in user_lower for word in ["portfolio", "allocation"]):
            intent = "portfolio_review"
        
        # Extract symbols (simple pattern matching)
        import re
        symbols = re.findall(r'\b[A-Z]{1,5}\b', user_input)
        
        return {
            "intent": intent,
            "symbols_mentioned": symbols,
            "analysis_type": "mixed",
            "urgency": "short_term",
            "risk_level": self.financial_context.risk_tolerance,
            "formatted_query": user_input,
            "context_needed": ["price_data", "technical_indicators"]
        }
    
    async def _query_fingpt(self, preprocessed_query: Dict[str, Any]) -> Any:
        """Step 2: Get financial analysis from FinGPT core"""
        try:
            # Use the existing SuperNova/FinGPT analysis
            formatted_query = preprocessed_query.get("formatted_query", "")
            portfolio_value = self.financial_context.user_portfolio_value
            
            # Call the existing FinGPT system
            recommendation = await self.fingpt_core.analyze_request(formatted_query, portfolio_value)
            
            return recommendation
            
        except Exception as e:
            logger.error(f"❌ FinGPT analysis failed: {e}")
            raise
    
    async def _format_response(self, fingpt_response, original_user_input: str) -> Dict[str, Any]:
        """Step 3: Format FinGPT response with LLM for natural conversation"""
        
        formatting_prompt = f"""
        You are a professional financial advisor assistant. Your job is to take technical financial analysis and present it in a conversational, engaging way.
        
        Original User Question: "{original_user_input}"
        
        Technical Analysis from FinGPT:
        Action: {fingpt_response.action}
        Symbol: {fingpt_response.symbol}
        Confidence: {fingpt_response.confidence:.1%}
        Entry Price: ${fingpt_response.entry_price:.2f}
        Target: ${fingpt_response.target_price:.2f}
        Stop Loss: ${fingpt_response.stop_loss:.2f}
        Rationale: {fingpt_response.rationale}
        
        Please create an engaging, conversational response that:
        1. Directly addresses the user's question
        2. Explains the recommendation in simple terms
        3. Highlights the key risks and opportunities
        4. Maintains the billionaire trader personality
        5. Uses emojis appropriately for visual appeal
        
        Format the response as if you're having a conversation with a friend who trusts your expertise.
        """
        
        try:
            if self.formatter_llm["client"] == "fallback":
                # Fallback: Use original FinGPT response
                return self._convert_fingpt_to_dict(fingpt_response)
            
            # Use LLM to format response
            formatted_text = await self._call_llm(self.formatter_llm, formatting_prompt)
            
            # Create enhanced response
            enhanced_response = self._convert_fingpt_to_dict(fingpt_response)
            enhanced_response["rationale"] = formatted_text
            
            return enhanced_response
            
        except Exception as e:
            logger.warning(f"⚠️ Response formatting failed, using original: {e}")
            return self._convert_fingpt_to_dict(fingpt_response)
    
    def _convert_fingpt_to_dict(self, fingpt_response) -> Dict[str, Any]:
        """Convert FinGPT response to dictionary format"""
        return {
            "action": fingpt_response.action,
            "confidence": fingpt_response.confidence,
            "symbol": fingpt_response.symbol,
            "asset_class": fingpt_response.asset_class.value if hasattr(fingpt_response.asset_class, 'value') else str(fingpt_response.asset_class),
            "entry_price": fingpt_response.entry_price,
            "target_price": fingpt_response.target_price,
            "stop_loss": fingpt_response.stop_loss,
            "position_size_percent": fingpt_response.position_size_percent,
            "probability_of_success": fingpt_response.probability_of_success,
            "expected_return": fingpt_response.expected_return,
            "max_drawdown_risk": fingpt_response.max_drawdown_risk,
            "holding_period": fingpt_response.holding_period,
            "rationale": fingpt_response.rationale,
            "key_factors": fingpt_response.key_factors,
            "risk_warnings": fingpt_response.risk_warnings,
            "market_context": fingpt_response.market_context,
            "timestamp": fingpt_response.timestamp.isoformat(),
            "analysis_duration_ms": fingpt_response.analysis_duration_ms
        }
    
    async def _call_llm(self, llm_client: Dict, prompt: str) -> str:
        """Call LLM with appropriate method based on provider"""
        try:
            config = llm_client["config"]
            
            if llm_client["client"] == "fallback":
                return prompt  # Return original for fallback
            
            elif "ollama" in str(type(llm_client["client"])):
                # Ollama call
                response = llm_client["client"].chat(
                    model=llm_client["model"],
                    messages=[{"role": "user", "content": prompt}],
                    options={
                        "num_predict": config.max_tokens,
                        "temperature": config.temperature
                    }
                )
                return response["message"]["content"]
            
            elif "openai" in str(type(llm_client["client"])):
                # OpenAI call
                response = await llm_client["client"].chat.completions.create(
                    model=llm_client["model"],
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=config.max_tokens,
                    temperature=config.temperature
                )
                return response.choices[0].message.content
            
            elif "anthropic" in str(type(llm_client["client"])):
                # Claude call
                response = await llm_client["client"].messages.create(
                    model=llm_client["model"],
                    max_tokens=config.max_tokens,
                    temperature=config.temperature,
                    messages=[{"role": "user", "content": prompt}]
                )
                return response.content[0].text
            
            elif "transformers" in str(type(llm_client["client"])):
                # HuggingFace local model call
                response = llm_client["client"](
                    prompt,
                    max_new_tokens=config.max_tokens,
                    temperature=config.temperature,
                    do_sample=True
                )
                return response[0]["generated_text"]
            
            else:
                logger.warning("⚠️ Unknown LLM client type, using fallback")
                return prompt
                
        except Exception as e:
            logger.error(f"❌ LLM call failed: {e}")
            return prompt  # Fallback to original
    
    def _update_financial_context(self, context: Dict[str, Any]):
        """Update financial context from provided data"""
        if "portfolio_value" in context:
            self.financial_context.user_portfolio_value = context["portfolio_value"]
        if "risk_tolerance" in context:
            self.financial_context.risk_tolerance = context["risk_tolerance"]
        if "time_horizon" in context:
            self.financial_context.time_horizon = context["time_horizon"]
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get status of the dual-LLM system"""
        return {
            "architecture": "dual_llm",
            "components": {
                "preprocessor_llm": {
                    "status": "active" if self.preprocessor_llm else "inactive",
                    "provider": self.preprocessor_config.provider.value if self.preprocessor_llm else "none",
                    "model": self.preprocessor_config.model_name if self.preprocessor_llm else "none"
                },
                "fingpt_core": {
                    "status": "active" if self.fingpt_core else "inactive",
                    "provider": "custom_fingpt"
                },
                "formatter_llm": {
                    "status": "active" if self.formatter_llm else "inactive",
                    "provider": self.formatter_config.provider.value if self.formatter_llm else "none",
                    "model": self.formatter_config.model_name if self.formatter_llm else "none"
                }
            },
            "conversation_history_length": len(self.conversation_history),
            "financial_context": {
                "portfolio_value": self.financial_context.user_portfolio_value,
                "risk_tolerance": self.financial_context.risk_tolerance,
                "time_horizon": self.financial_context.time_horizon
            }
        }

# Factory function to create configured SuperNova instance
def create_supernova_dual_llm(use_local_models: bool = True) -> SuperNovaOrchestrator:
    """
    Factory function to create SuperNova with Dual-LLM architecture
    
    Args:
        use_local_models: If True, uses local models for privacy. If False, uses API models.
    
    Returns:
        Configured SuperNovaOrchestrator instance
    """
    
    if use_local_models:
        # Local models for privacy and cost efficiency
        preprocessor_config = LLMConfig(
            provider=LLMProvider.OLLAMA_LOCAL,
            model_name="llama2:7b",  # You can use any Ollama model
            temperature=0.3,  # Lower temperature for preprocessing
            max_tokens=1000
        )
        
        formatter_config = LLMConfig(
            provider=LLMProvider.OLLAMA_LOCAL,
            model_name="llama2:7b",  # Same or different model for formatting
            temperature=0.7,  # Higher temperature for creative formatting
            max_tokens=1500
        )
        
    else:
        # API-based models (require API keys)
        preprocessor_config = LLMConfig(
            provider=LLMProvider.OPENAI_GPT4,
            model_name="gpt-4",
            api_key="your_openai_api_key_here",
            temperature=0.3,
            max_tokens=1000
        )
        
        formatter_config = LLMConfig(
            provider=LLMProvider.OPENAI_GPT4,
            model_name="gpt-4",
            api_key="your_openai_api_key_here",
            temperature=0.7,
            max_tokens=1500
        )
    
    return SuperNovaOrchestrator(
        preprocessor_config=preprocessor_config,
        formatter_config=formatter_config,
        use_local_llms=use_local_models
    )
