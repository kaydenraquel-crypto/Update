"""
Simple test of SuperNova Enhanced AI System
"""

import asyncio
import os
from datetime import datetime

# Set a dummy API key for testing (optional)
# os.environ["CLAUDE_API_KEY"] = "your-key-here"

async def test_enhanced_ai():
    """Simple test of the enhanced AI system"""
    try:
        print("TESTING SuperNova Enhanced AI System...")
        print("=" * 50)

        # Import the enhanced AI service
        from enhanced_ai_service import enhanced_ai_service

        print("SUCCESS: Enhanced AI service loaded successfully")

        # Test basic market data collection
        print("\nTesting market data collection...")
        market_data = enhanced_ai_service._get_basic_market_data("AAPL", "1d")
        print(f"Market data for AAPL: {market_data.get('current_price', 'N/A')}")

        # Test RAG system initialization
        print("\nTesting RAG system...")
        from rag_document_processor import rag_processor
        await rag_processor.initialize_sample_data()
        print("SUCCESS: RAG system initialized with sample data")

        # Test enhanced AI analysis
        print("\nTesting enhanced AI analysis...")
        result = await enhanced_ai_service.enhanced_ai_analysis(
            query="Should I buy Apple stock for long-term growth?",
            symbol="AAPL",
            analysis_type="comprehensive",
            portfolio_value=50000.0
        )

        print(f"Analysis completed!")
        print(f"Confidence Score: {result.get('confidence_score', 'N/A')}")
        print(f"Number of Agent Responses: {len(result.get('agent_responses', []))}")

        # Show a preview of the analysis
        analysis_preview = result.get('final_analysis', 'No analysis available')[:500]
        print(f"\nAnalysis Preview:\n{analysis_preview}...")

        print("\n" + "=" * 50)
        print("SUCCESS: SuperNova Enhanced AI test completed successfully!")
        print("\nNext Steps:")
        print("1. Set CLAUDE_API_KEY environment variable for full AI features")
        print("2. Start the API server: python deploy_enhanced_ai.py --mode api")
        print("3. Begin real-time streaming integration")

        return True

    except Exception as e:
        print(f"ERROR: Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = asyncio.run(test_enhanced_ai())
    if success:
        print("\nSUCCESS: Test completed successfully!")
    else:
        print("\nERROR: Test failed - check errors above")