import asyncio
import os, sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from enhanced_ai_service import enhanced_ai_service


async def main():
    res = await enhanced_ai_service.enhanced_ai_analysis(
        query="Analyze AAPL for a long-term position with risk.",
        symbol="AAPL",
        analysis_type="comprehensive",
        portfolio_value=25000.0,
    )
    print("analysis_present=", bool(res.get("analysis")))
    print("agent_responses=", len(res.get("agent_responses", [])))
    print("confidence=", res.get("confidence_score"))


if __name__ == "__main__":
    asyncio.run(main())
