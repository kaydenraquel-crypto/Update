#!/usr/bin/env python3
"""
Test script to demonstrate FinRobot integration with SuperNova
Flow: User -> Claude -> FinRobot -> Claude -> User
"""

import asyncio
import sys
import os

# Add FinRobot-master to path
finrobot_path = os.path.join(os.path.dirname(__file__), "FinRobot-master")
if os.path.exists(finrobot_path) and finrobot_path not in sys.path:
    sys.path.insert(0, finrobot_path)

from supernova.SuperNovaEnhanced import SuperNovaEnhanced

async def test_finrobot_flow():
    """Test the complete user>claude>finrobot>claude>user flow"""
    print("Testing FinRobot Integration Flow")
    print("=" * 50)

    # Initialize SuperNova with FinRobot
    from supernova.SuperNovaEnhanced import ClaudeConfig, RemoteFinGPTConfig

    claude_config = ClaudeConfig()
    fingpt_config = RemoteFinGPTConfig()

    supernova = SuperNovaEnhanced(claude_config, fingpt_config)
    await supernova.initialize()

    # Test query that demonstrates the flow
    test_queries = [
        "Should I buy AAPL stock right now?",
        "What's your analysis on TSLA for the next month?",
        "Compare NVDA vs AMD for AI investment opportunities"
    ]

    for i, query in enumerate(test_queries, 1):
        print(f"\nTest Query {i}: {query}")
        print("-" * 40)

        try:
            # This will go: User -> Claude -> FinRobot -> Claude -> User
            result = await supernova.analyze_query(query)

            print(f"Action: {result.get('action', 'N/A')}")
            print(f"Confidence: {result.get('confidence', 0):.2f}")
            print(f"Symbol: {result.get('symbol', 'N/A')}")
            print(f"Rationale: {result.get('rationale', 'N/A')[:200]}...")
            print(f"Source: {result.get('source', 'N/A')}")
            print(f"Architecture: {result.get('architecture', 'N/A')}")

        except Exception as e:
            print(f"Error: {e}")

        print("-" * 40)

if __name__ == "__main__":
    print("NovaSignal FinRobot Integration Test")
    print("Flow: User -> Claude -> FinRobot -> Claude -> User")
    print()

    # Run the async test
    asyncio.run(test_finrobot_flow())

    print("\nFinRobot integration test completed!")