"""
SuperNova AI Enhanced Service
LangGraph-powered financial AI with agentic RAG and multi-agent workflows
"""

import os
import asyncio
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import logging

# Core AI Libraries
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, END
# from langgraph.prebuilt import ToolExecutor  # Not needed for this implementation
from langchain_core.tools import tool

# Vector Database & RAG
import chromadb
from chromadb.utils import embedding_functions
from sentence_transformers import SentenceTransformer
try:
    from sentence_transformers import CrossEncoder
except Exception:
    CrossEncoder = None
import numpy as np

# Financial Data
import yfinance as yf
import pandas as pd
import requests
from typing_extensions import TypedDict, Annotated
from operator import add

# Reducer that keeps the existing (left) value during merges
def keep_left(x, y):
    return x if x is not None else y

def coalesce(x, y):
    """Prefer non-empty values when merging across branches."""
    empty_like = (None, "", [])
    return x if x not in empty_like else y

def merge_agent_responses(a, b):
    """Merge agent_responses lists by agent key (last write wins)."""
    out = {}
    if a:
        for item in a:
            key = item.get("agent", f"a_{len(out)}")
            out[key] = item
    if b:
        for item in b:
            key = item.get("agent", f"b_{len(out)}")
            out[key] = item
    return list(out.values())

# Import existing AI service functions (avoiding the problematic global instance)
# from backend.ai_trading_service import AITradingService

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SuperNovaState(TypedDict):
    """State for SuperNova AI agent workflows"""
    messages: Annotated[List[dict], add]
    query: Annotated[str, coalesce]
    symbol: Annotated[str, coalesce]
    analysis_type: Annotated[str, coalesce]
    portfolio_value: Annotated[float, keep_left]
    timeframe: Annotated[str, coalesce]
    market_data: Annotated[Optional[Dict[str, Any]], keep_left]
    financial_docs: Annotated[Optional[List[str]], keep_left]
    rag_context: Annotated[Optional[List[str]], keep_left]
    agent_responses: Annotated[List[Dict[str, Any]], merge_agent_responses]
    final_analysis: Annotated[Optional[str], keep_left]
    confidence_score: Annotated[float, keep_left]
    reasoning_steps: Annotated[List[str], add]

class SuperNovaEnhancedAI:
    """Enhanced AI service with LangGraph workflows and agentic RAG"""

    def __init__(self):
        # Initialize base AI service (will be set up later to avoid import issues)
        self.base_ai = None

        # Initialize unified LLM provider (Anthropic/OpenAI/Ollama)
        try:
            from backend.ai_agents.llm_provider import LLMProvider
            self.llm = LLMProvider(
                provider=os.getenv("SUPER_NOVA_LLM_PROVIDER", None),
                model=os.getenv("SUPER_NOVA_LLM_MODEL", None),
                temperature=float(os.getenv("SUPER_NOVA_LLM_TEMPERATURE", "0.1")),
                max_tokens=int(os.getenv("SUPER_NOVA_LLM_MAX_TOKENS", "4000")),
            )
        except Exception as e:
            logger.error(f"Failed to initialize LLMProvider: {e}")
            self.llm = None

        # Initialize vector database
        self.chroma_client = chromadb.Client()
        # Stronger embedding model with fallback via env var
        embed_model = os.getenv("SUPERNOVA_EMBED_MODEL", "BAAI/bge-m3")
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name=embed_model
        )

        # Create collections for different document types
        self.financial_docs_collection = self.chroma_client.create_collection(
            name="financial_docs",
            embedding_function=self.embedding_function,
            get_or_create=True
        )

        self.market_insights_collection = self.chroma_client.create_collection(
            name="market_insights",
            embedding_function=self.embedding_function,
            get_or_create=True
        )

        # Optional reranker for better retrieval precision
        self.reranker = None
        try:
            if CrossEncoder is not None:
                reranker_model = os.getenv("SUPERNOVA_RERANKER_MODEL", "BAAI/bge-reranker-base")
                self.reranker = CrossEncoder(reranker_model)
                logger.info(f"Reranker initialized: {reranker_model}")
        except Exception as e:
            logger.warning(f"Reranker unavailable: {e}")

        # Initialize LangGraph workflow
        self.workflow = self._create_langgraph_workflow()

        logger.info("SuperNova Enhanced AI initialized successfully")

    def _bm25_rank(self, query: str, candidates: list[str], top_k: int = 10) -> list[str]:
        """Optional BM25 ranking of candidate docs for robustness (lexical)."""
        try:
            from rank_bm25 import BM25Okapi
            import re
            def tok(t: str):
                return re.findall(r"\w+", t.lower())
            tokenized_docs = [tok(d) for d in candidates]
            bm25 = BM25Okapi(tokenized_docs)
            scores = bm25.get_scores(tok(query))
            ranked = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)[:top_k]
            return [d for d, _ in ranked]
        except Exception:
            return candidates[:top_k]

    def _get_basic_market_data(self, symbol: str, timeframe: str) -> Dict[str, Any]:
        """Get basic market data using yfinance"""
        try:
            ticker = yf.Ticker(symbol)
            hist = ticker.history(period="5d", interval="1h")

            if hist.empty:
                return {"error": f"No data available for {symbol}"}

            latest = hist.iloc[-1]
            return {
                "symbol": symbol,
                "current_price": float(latest['Close']),
                "volume": int(latest['Volume']),
                "high": float(latest['High']),
                "low": float(latest['Low']),
                "open": float(latest['Open']),
                "timestamp": latest.name.isoformat(),
                "price_data": hist.tail(20).to_dict()  # Last 20 data points
            }
        except Exception as e:
            logger.error(f"Error getting market data for {symbol}: {e}")
            return {"error": str(e), "symbol": symbol}

    def _generate_basic_technical_analysis(self, market_data: Dict[str, Any]) -> str:
        """Generate basic technical analysis"""
        try:
            if "error" in market_data:
                return f"Unable to analyze due to data error: {market_data['error']}"

            current_price = market_data.get("current_price", 0)
            volume = market_data.get("volume", 0)
            high = market_data.get("high", 0)
            low = market_data.get("low", 0)

            analysis = f"""
            Basic Technical Analysis:
            - Current Price: ${current_price:.2f}
            - Session High: ${high:.2f}
            - Session Low: ${low:.2f}
            - Volume: {volume:,}
            - Price Range: {((high - low) / current_price * 100):.2f}%
            """

            return analysis.strip()

        except Exception as e:
            return f"Technical analysis error: {str(e)}"

    def _generate_basic_fundamental_analysis(self, market_data: Dict[str, Any]) -> str:
        """Generate basic fundamental analysis"""
        try:
            if "error" in market_data:
                return f"Unable to analyze due to data error: {market_data['error']}"

            company_info = market_data.get("company_info", {})
            pe_ratio = company_info.get("forwardPE", "N/A")
            market_cap = company_info.get("marketCap", "N/A")
            sector = company_info.get("sector", "N/A")

            analysis = f"""
            Basic Fundamental Analysis:
            - Market Cap: {market_cap}
            - P/E Ratio: {pe_ratio}
            - Sector: {sector}
            - Business Summary: {company_info.get('longBusinessSummary', 'N/A')[:200]}...
            """

            return analysis.strip()

        except Exception as e:
            return f"Fundamental analysis error: {str(e)}"

    def _generate_basic_sentiment_analysis(self, market_data: Dict[str, Any]) -> str:
        """Generate basic sentiment analysis"""
        try:
            news_data = market_data.get("recent_news", [])
            news_count = len(news_data)

            analysis = f"""
            Basic Sentiment Analysis:
            - Recent News Articles: {news_count}
            - News Headlines Available: {news_count > 0}
            - Market Sentiment: Neutral (basic analysis)
            """

            if news_data:
                analysis += f"\n- Latest Headline: {news_data[0].get('title', 'N/A')[:100]}..."

            return analysis.strip()

        except Exception as e:
            return f"Sentiment analysis error: {str(e)}"

    def _generate_basic_risk_analysis(self, market_data: Dict[str, Any]) -> str:
        """Generate basic risk analysis"""
        try:
            current_price = market_data.get("current_price", 0)
            high = market_data.get("high", 0)
            low = market_data.get("low", 0)

            volatility = ((high - low) / current_price * 100) if current_price > 0 else 0

            analysis = f"""
            Basic Risk Analysis:
            - Session Volatility: {volatility:.2f}%
            - Price Stability: {'High' if volatility < 2 else 'Medium' if volatility < 5 else 'Low'}
            - Risk Level: {'Low' if volatility < 3 else 'Medium' if volatility < 6 else 'High'}
            """

            return analysis.strip()

        except Exception as e:
            return f"Risk analysis error: {str(e)}"

    async def _llm_ask(self, system_prompt: str, user_prompt: str) -> str:
        """LLM call via unified provider with graceful fallback."""
        if self.llm is None:
            return "[LLM unavailable] Please configure SUPER_NOVA_LLM_PROVIDER."
        try:
            return await self.llm.generate(system_prompt, user_prompt)
        except Exception as e:
            logger.error(f"LLM error: {e}")
            return f"LLM temporarily unavailable. Error: {str(e)}"

    def _create_langgraph_workflow(self) -> StateGraph:
        """Create LangGraph workflow for multi-agent financial analysis"""

        workflow = StateGraph(SuperNovaState)

        # Add agent nodes
        workflow.add_node("data_collector", self._data_collection_agent)
        workflow.add_node("rag_retriever", self._rag_retrieval_agent)
        workflow.add_node("technical_analyst", self._technical_analysis_agent)
        workflow.add_node("fundamental_analyst", self._fundamental_analysis_agent)
        workflow.add_node("sentiment_analyst", self._sentiment_analysis_agent)
        workflow.add_node("portfolio_optimizer", self._portfolio_optimizer_agent)
        workflow.add_node("backtest_agent", self._backtest_agent)
        workflow.add_node("risk_assessor", self._risk_assessment_agent)
        workflow.add_node("synthesis_agent", self._synthesis_agent)

        # Define workflow edges
        workflow.set_entry_point("data_collector")
        workflow.add_edge("data_collector", "rag_retriever")
        workflow.add_edge("rag_retriever", "technical_analyst")
        workflow.add_edge("rag_retriever", "fundamental_analyst")
        workflow.add_edge("rag_retriever", "sentiment_analyst")
        workflow.add_edge("rag_retriever", "portfolio_optimizer")
        workflow.add_edge("rag_retriever", "backtest_agent")
        workflow.add_edge("technical_analyst", "risk_assessor")
        workflow.add_edge("fundamental_analyst", "risk_assessor")
        workflow.add_edge("sentiment_analyst", "risk_assessor")
        workflow.add_edge("portfolio_optimizer", "risk_assessor")
        workflow.add_edge("backtest_agent", "risk_assessor")
        workflow.add_edge("risk_assessor", "synthesis_agent")
        workflow.add_edge("synthesis_agent", END)

        return workflow.compile()

    async def _data_collection_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Collect comprehensive market data for analysis"""
        try:
            symbol = state["symbol"]
            timeframe = state.get("timeframe", "1d")
            logger.info(f"Data collection: symbol={symbol!r}, timeframe={timeframe!r}")

            # Simplified market data collection using yfinance directly
            market_data = self._get_basic_market_data(symbol, timeframe)

            # Enhanced data collection
            ticker = yf.Ticker(symbol)

            # Get additional data
            info = ticker.info
            try:
                financials = ticker.financials
                balance_sheet = ticker.balance_sheet
                cash_flow = ticker.cashflow
                news = ticker.news[:10] if hasattr(ticker, 'news') and ticker.news else []
            except:
                financials = pd.DataFrame()
                balance_sheet = pd.DataFrame()
                cash_flow = pd.DataFrame()
                news = []

            enhanced_data = {
                **market_data,
                "company_info": info,
                "financials": financials.to_dict() if not financials.empty else {},
                "balance_sheet": balance_sheet.to_dict() if not balance_sheet.empty else {},
                "cash_flow": cash_flow.to_dict() if not cash_flow.empty else {},
                "recent_news": news
            }

            state["market_data"] = enhanced_data
            state["reasoning_steps"].append(f"Collected comprehensive data for {symbol}")

            return state

        except Exception as e:
            logger.error(f"Data collection error: {e}")
            state["market_data"] = {}
            return state

    async def _rag_retrieval_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Retrieve relevant context using agentic RAG"""
        try:
            query = state["query"]
            symbol = state["symbol"]

            # Create search query combining user query and symbol
            search_query = f"{query} {symbol} financial analysis market trends"

            # Search financial documents collection
            financial_results = self.financial_docs_collection.query(
                query_texts=[search_query],
                n_results=15
            )

            # Search market insights collection
            market_results = self.market_insights_collection.query(
                query_texts=[search_query],
                n_results=15
            )

            # Combine and optionally rerank results
            candidates = []
            if financial_results.get("documents"):
                candidates.extend(financial_results["documents"][0])
            if market_results.get("documents"):
                candidates.extend(market_results["documents"][0])

            rag_context = []
            try:
                # First, BM25 lexical ranking to improve recall on keyword-heavy queries
                bm25_top = self._bm25_rank(search_query, candidates, top_k=20) if candidates else []

                # Then, rerank with cross-encoder if available
                if getattr(self, "reranker", None) and bm25_top:
                    pairs = [(search_query, doc) for doc in bm25_top]
                    scores = self.reranker.predict(pairs)
                    ranked = sorted(zip(bm25_top, scores), key=lambda x: x[1], reverse=True)[:10]
                    rag_context = [doc for doc, _ in ranked]
                else:
                    rag_context = bm25_top[:10] if bm25_top else candidates[:10]
            except Exception as e:
                logger.warning(f"Hybrid ranking failed, using raw candidates: {e}")
                rag_context = candidates[:10]

            state["rag_context"] = rag_context
            state["reasoning_steps"].append(f"Retrieved {len(rag_context)} relevant documents")

            return state

        except Exception as e:
            logger.error(f"RAG retrieval error: {e}")
            state["rag_context"] = []
            return state

    async def _technical_analysis_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Advanced technical analysis using existing agents + Claude 4"""
        try:
            # Generate basic technical analysis
            base_technical = self._generate_basic_technical_analysis(state["market_data"])

            # Compute indicators via tools for grounding
            try:
                from backend.ai_agents.tools import compute_indicators
                sym = state.get("symbol")
                ind = compute_indicators(sym, period="180d", interval="1d")
                indicators_text = f"Computed Indicators: {ind}"
            except Exception as e:
                indicators_text = f"Indicators unavailable: {e}"
                ind = None

            # Enhanced analysis with Claude 4
            technical_prompt = f"""
            As an expert technical analyst, provide advanced analysis for {state["symbol"]}.

            Base Technical Analysis: {base_technical}
            {indicators_text}
            Market Data: {state["market_data"]}
            RAG Context: {state["rag_context"]}

            Provide:
            1. Advanced pattern recognition
            2. Multi-timeframe analysis
            3. Volume analysis
            4. Support/resistance levels
            5. Technical indicators convergence/divergence
            6. Entry/exit recommendations with precise levels
            """

            enhanced_content = await self._llm_ask(
                "You are an expert technical analyst with 20+ years experience.",
                technical_prompt
            )

            technical_response = {
                "agent": "technical_analyst",
                "base_analysis": base_technical,
                "enhanced_analysis": enhanced_content,
                "timestamp": datetime.now().isoformat(),
                "tool_result": ind,
            }

            state["agent_responses"].append(technical_response)
            state["reasoning_steps"].append("Completed enhanced technical analysis")

            return state

        except Exception as e:
            logger.error(f"Technical analysis error: {e}")
            return state

    async def _fundamental_analysis_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Enhanced fundamental analysis with financial data deep dive"""
        try:
            # Generate basic fundamental analysis
            base_fundamental = self._generate_basic_fundamental_analysis(state["market_data"])

            # Enhanced analysis with Claude 4
            fundamental_prompt = f"""
            As an expert fundamental analyst, provide comprehensive analysis for {state["symbol"]}.

            Base Fundamental Analysis: {base_fundamental}
            Financial Data: {state["market_data"]}
            RAG Context: {state["rag_context"]}

            Analyze:
            1. Financial statement analysis (Income, Balance Sheet, Cash Flow)
            2. Ratio analysis (P/E, P/B, ROE, ROA, Debt ratios)
            3. Growth metrics and trends
            4. Competitive positioning
            5. Industry outlook
            6. Valuation models (DCF, comparable companies)
            7. Management quality and corporate governance
            """

            enhanced_content = await self._llm_ask(
                "You are a CFA charterholder with expertise in equity research.",
                fundamental_prompt
            )

            fundamental_response = {
                "agent": "fundamental_analyst",
                "base_analysis": base_fundamental,
                "enhanced_analysis": enhanced_content,
                "timestamp": datetime.now().isoformat()
            }

            state["agent_responses"].append(fundamental_response)
            state["reasoning_steps"].append("Completed enhanced fundamental analysis")

            return state

        except Exception as e:
            logger.error(f"Fundamental analysis error: {e}")
            return state

    async def _sentiment_analysis_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Advanced sentiment analysis with news and social media"""
        try:
            # Generate basic sentiment analysis
            base_sentiment = self._generate_basic_sentiment_analysis(state["market_data"])

            # Enhanced sentiment with Claude 4
            news_data = state["market_data"].get("recent_news", [])
            news_text = "\n".join([f"- {item.get('title', '')}: {item.get('summary', '')}"
                                  for item in news_data[:5]])

            sentiment_prompt = f"""
            As an expert market sentiment analyst, analyze sentiment for {state["symbol"]}.

            Base Sentiment Analysis: {base_sentiment}
            Recent News: {news_text}
            RAG Context: {state["rag_context"]}

            Provide:
            1. News sentiment scoring (-1 to +1)
            2. Market momentum indicators
            3. Social media sentiment trends
            4. Institutional vs retail sentiment
            5. Fear & Greed indicators
            6. Sentiment-driven price targets
            7. Timeline for sentiment shifts
            """

            enhanced_content = await self._llm_ask(
                "You are an expert in behavioral finance and market psychology.",
                sentiment_prompt,
            )

            sentiment_response = {
                "agent": "sentiment_analyst",
                "base_analysis": base_sentiment,
                "enhanced_analysis": enhanced_content,
                "timestamp": datetime.now().isoformat()
            }

            state["agent_responses"].append(sentiment_response)
            state["reasoning_steps"].append("Completed enhanced sentiment analysis")

            return state

        except Exception as e:
            logger.error(f"Sentiment analysis error: {e}")
            return state

    async def _portfolio_optimizer_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Portfolio optimization and sizing suggestions"""
        try:
            sym = state.get("symbol")
            portfolio_value = state.get("portfolio_value", 10000)
            try:
                from backend.ai_agents.tools import optimize_portfolio
                # Use a small universe around the symbol for demonstration
                universe = [sym, "SPY", "TLT"] if sym not in ("SPY", "TLT") else [sym, "QQQ", "TLT"]
                opt = optimize_portfolio(universe, period="365d", interval="1d")
            except Exception as e:
                opt = {"error": f"optimizer_unavailable: {e}"}

            # Summarize with the LLM if available
            summary_prompt = f"""
            Given the following portfolio optimization result, provide a brief recommendation
            on allocation, specifically highlighting the role of {sym} and any hedging assets.

            Portfolio Value: ${portfolio_value:,.2f}
            Optimization Result: {opt}
            """
            enhanced = await self._llm_ask(
                "You are a portfolio manager providing concise allocation advice.",
                summary_prompt,
            )

            response = {
                "agent": "portfolio_optimizer",
                "base_analysis": str(opt),
                "enhanced_analysis": enhanced,
                "timestamp": datetime.now().isoformat(),
                "tool_result": opt,
            }
            state["agent_responses"].append(response)
            state["reasoning_steps"].append("Completed portfolio optimization analysis")
            return state
        except Exception as e:
            logger.error(f"Portfolio optimizer error: {e}")
            return state

    async def _backtest_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Simple backtest agent to contextualize performance"""
        try:
            sym = state.get("symbol")
            try:
                from backend.ai_agents.tools import run_backtest
                # Prefer a simple SMA crossover strategy; fallback in tool handles errors
                bt = run_backtest(sym, strategy="sma_crossover")
            except Exception as e:
                bt = {"error": f"backtest_unavailable: {e}"}

            summary_prompt = f"""
            Interpret the following naive backtest result and explain whether it supports
            a constructive, neutral, or cautious stance on {sym}. Keep it brief.

            Backtest Result: {bt}
            """
            enhanced = await self._llm_ask(
                "You are a quantitative analyst summarizing backtest results.",
                summary_prompt,
            )

            response = {
                "agent": "backtest_agent",
                "base_analysis": str(bt),
                "enhanced_analysis": enhanced,
                "timestamp": datetime.now().isoformat(),
                "tool_result": bt,
            }
            state["agent_responses"].append(response)
            state["reasoning_steps"].append("Completed backtest analysis")
            return state
        except Exception as e:
            logger.error(f"Backtest agent error: {e}")
            return state

    async def _risk_assessment_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Comprehensive risk assessment"""
        try:
            # Generate basic risk analysis
            base_risk = self._generate_basic_risk_analysis(state["market_data"])

            # Compute VaR/ES for grounding
            try:
                from backend.ai_agents.tools import compute_var_es
                sym = state.get("symbol")
                risk_stats = compute_var_es(sym, period="365d", interval="1d", alpha=0.95)
                risk_text = f"Risk Stats (VaR/ES): {risk_stats}"
            except Exception as e:
                risk_text = f"Risk stats unavailable: {e}"
                risk_stats = None

            # Get all previous agent analyses
            technical_analysis = next((r for r in state["agent_responses"] if r["agent"] == "technical_analyst"), {})
            fundamental_analysis = next((r for r in state["agent_responses"] if r["agent"] == "fundamental_analyst"), {})
            sentiment_analysis = next((r for r in state["agent_responses"] if r["agent"] == "sentiment_analyst"), {})

            risk_prompt = f"""
            As a chief risk officer, provide comprehensive risk assessment for {state["symbol"]}.

            Base Risk Analysis: {base_risk}
            {risk_text}
            Technical Analysis: {technical_analysis.get('enhanced_analysis', '')}
            Fundamental Analysis: {fundamental_analysis.get('enhanced_analysis', '')}
            Sentiment Analysis: {sentiment_analysis.get('enhanced_analysis', '')}
            Portfolio Value: {state["portfolio_value"]}

            Assess:
            1. Market risk (beta, volatility, correlations)
            2. Credit risk (if applicable)
            3. Liquidity risk
            4. Operational risk
            5. Regulatory risk
            6. ESG risks
            7. Black swan event scenarios
            8. Position sizing recommendations
            9. Hedging strategies
            10. Stop-loss levels
            """

            enhanced_content = await self._llm_ask(
                "You are a chief risk officer at a major investment firm.",
                risk_prompt,
            )

            risk_response = {
                "agent": "risk_assessor",
                "base_analysis": base_risk,
                "enhanced_analysis": enhanced_content,
                "timestamp": datetime.now().isoformat(),
                "tool_result": risk_stats,
            }

            state["agent_responses"].append(risk_response)
            state["reasoning_steps"].append("Completed comprehensive risk assessment")

            return state

        except Exception as e:
            logger.error(f"Risk assessment error: {e}")
            return state

    async def _synthesis_agent(self, state: SuperNovaState) -> SuperNovaState:
        """Synthesize all analyses into final recommendation"""
        try:
            # Collect all agent responses
            all_analyses = "\n\n".join([
                f"=== {response['agent'].upper()} ===\n{response['enhanced_analysis']}"
                for response in state["agent_responses"]
            ])

            synthesis_prompt = f"""
            As the chief investment officer, synthesize all analyses into a final recommendation for {state["symbol"]}.

            User Query: {state["query"]}
            Portfolio Value: ${state["portfolio_value"]:,.2f}
            Analysis Type: {state["analysis_type"]}

            ALL AGENT ANALYSES:
            {all_analyses}

            Provide a comprehensive final recommendation including:
            1. Executive Summary (2-3 sentences)
            2. Investment Thesis
            3. Key Catalysts and Risks
            4. Price Targets (1 month, 3 month, 12 month)
            5. Position Sizing Recommendation
            6. Entry Strategy
            7. Exit Strategy
            8. Risk Management
            9. Confidence Level (1-10)
            10. Alternative Scenarios

            Format as a professional investment research report.
            """

            final_content = await self._llm_ask(
                "You are a chief investment officer providing final investment recommendations.",
                synthesis_prompt,
            )

            state["final_analysis"] = final_content
            state["confidence_score"] = self._calculate_confidence_score(state)
            state["reasoning_steps"].append("Synthesized final investment recommendation")

            return state

        except Exception as e:
            logger.error(f"Synthesis error: {e}")
            state["final_analysis"] = "Error in synthesis phase"
            state["confidence_score"] = 0.0
            return state

    def _calculate_confidence_score(self, state: SuperNovaState) -> float:
        """Calculate confidence score based on agent consensus"""
        try:
            # Simple confidence calculation based on available data
            score = 0.5  # Base score

            # Add points for data quality
            if state.get("market_data"):
                score += 0.1
            if state.get("rag_context"):
                score += 0.1
            if len(state.get("agent_responses", [])) >= 4:
                score += 0.2

            # Cap at 1.0
            return min(score, 1.0)

        except Exception as e:
            logger.error(f"Confidence calculation error: {e}")
            return 0.5

    async def enhanced_ai_analysis(self,
                                 query: str,
                                 symbol: str,
                                 analysis_type: str = "comprehensive",
                                 portfolio_value: float = 10000.0,
                                 timeframe: str = "1d") -> Dict[str, Any]:
        """Main entry point for enhanced AI analysis"""
        try:
            # Initialize state
            initial_state = {
                "messages": [],
                "query": query,
                "symbol": symbol,
                "analysis_type": analysis_type,
                "portfolio_value": portfolio_value,
                "timeframe": timeframe,
                "market_data": None,
                "financial_docs": None,
                "rag_context": None,
                "agent_responses": [],
                "final_analysis": None,
                "confidence_score": 0.0,
                "reasoning_steps": []
            }

            # Run the LangGraph workflow
            final_state = await self.workflow.ainvoke(initial_state)

            # Format response
            # Extract structured tool outputs from agent responses
            tools = {"indicators": None, "risk_stats": None, "portfolio": None, "backtest": None}
            for ar in final_state.get("agent_responses", []):
                agent = ar.get("agent")
                if agent == "technical_analyst":
                    tools["indicators"] = ar.get("tool_result")
                elif agent == "risk_assessor":
                    tools["risk_stats"] = ar.get("tool_result")
                elif agent == "portfolio_optimizer":
                    tools["portfolio"] = ar.get("tool_result")
                elif agent == "backtest_agent":
                    tools["backtest"] = ar.get("tool_result")

            response = {
                "analysis": final_state["final_analysis"],
                "confidence_score": final_state["confidence_score"],
                "agent_responses": final_state["agent_responses"],
                "reasoning_steps": final_state["reasoning_steps"],
                "market_data": final_state["market_data"],
                "rag_context": final_state["rag_context"],
                "tools": tools,
                "timestamp": datetime.now().isoformat(),
                "processing_time": None,  # Would need to track timing
                "symbol": symbol,
                "query": query,
                "analysis_type": analysis_type
            }

            logger.info(f"Enhanced AI analysis completed for {symbol}")
            return response

        except Exception as e:
            logger.error(f"Enhanced AI analysis error: {e}")
            return {
                "analysis": f"Error in enhanced AI analysis: {str(e)}",
                "confidence_score": 0.0,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }

    async def add_financial_document(self, document: str, metadata: Dict[str, Any] = None):
        """Add financial document to RAG system"""
        try:
            # Generate embeddings and store in ChromaDB
            doc_id = f"doc_{datetime.now().timestamp()}"

            self.financial_docs_collection.add(
                documents=[document],
                metadatas=[metadata or {}],
                ids=[doc_id]
            )

            logger.info(f"Added financial document to RAG system: {doc_id}")

        except Exception as e:
            logger.error(f"Error adding document: {e}")

    async def add_market_insight(self, insight: str, metadata: Dict[str, Any] = None):
        """Add market insight to RAG system"""
        try:
            insight_id = f"insight_{datetime.now().timestamp()}"

            self.market_insights_collection.add(
                documents=[insight],
                metadatas=[metadata or {}],
                ids=[insight_id]
            )

            logger.info(f"Added market insight to RAG system: {insight_id}")

        except Exception as e:
            logger.error(f"Error adding insight: {e}")

# Global instance
enhanced_ai_service = SuperNovaEnhancedAI()

if __name__ == "__main__":
    # Test the enhanced AI service
    async def test_enhanced_ai():
        result = await enhanced_ai_service.enhanced_ai_analysis(
            query="Should I buy Apple stock for a long-term investment?",
            symbol="AAPL",
            analysis_type="comprehensive",
            portfolio_value=50000.0
        )
        print(f"Analysis: {result['analysis']}")
        print(f"Confidence: {result['confidence_score']}")

    asyncio.run(test_enhanced_ai())
