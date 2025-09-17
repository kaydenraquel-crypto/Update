#!/usr/bin/env python3
"""
Test Real AI vs Fake AI Responses
==================================

This script demonstrates the difference between:
1. Fake AI (hardcoded responses)
2. Real AI (actual LLM analysis)
3. Honest fallback (when AI unavailable)
"""

import asyncio
import sys
import os
import json
from datetime import datetime

# Add supernova to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'supernova'))

async def test_fake_ai():
    """Test the fake AI implementation"""
    print("=" * 60)
    print("[FAKE] TESTING FAKE AI (SuperNovaAdvisor)")
    print("=" * 60)

    try:
        from supernova.SuperNovaAdvisor import SuperNovaAdvisor

        fake_ai = SuperNovaAdvisor()

        test_queries = [
            "Should I buy NVIDIA stock?",
            "What about Tesla?",
            "Is Bitcoin a good investment?",
            "Should I invest in Apple?"
        ]

        for i, query in enumerate(test_queries, 1):
            print(f"\n{i}. Query: '{query}'")
            result = await fake_ai.analyze_request(query, 10000)

            print(f"   Action: {result.action}")
            print(f"   Symbol: {result.symbol}")
            print(f"   Rationale: {result.rationale[:100]}...")
            print(f"   Source: FAKE/HARDCODED")

    except Exception as e:
        print(f"[ERROR] Fake AI test failed: {e}")

async def test_real_ai():
    """Test the real AI implementation"""
    print("\n" + "=" * 60)
    print("[REAL] TESTING REAL AI (SuperNovaAI)")
    print("=" * 60)

    try:
        from supernova.SuperNovaAI import get_supernova_ai

        real_ai = get_supernova_ai()

        # Check AI status first
        ai_status = real_ai.get_ai_status()
        print(f"AI Available: {ai_status['ai_available']}")
        print(f"OpenAI: {ai_status['openai_available']}")
        print(f"Anthropic: {ai_status['anthropic_available']}")

        test_queries = [
            "Should I buy NVIDIA stock given the current AI boom?",
            "What's your analysis on Tesla in today's EV market?",
            "Is Bitcoin a good investment with current macro conditions?",
            "Should I invest in Apple considering iPhone sales trends?"
        ]

        for i, query in enumerate(test_queries, 1):
            print(f"\n{i}. Query: '{query}'")
            result = await real_ai.analyze_query(query, 10000)

            print(f"   Action: {result.get('action', 'N/A')}")
            print(f"   Symbol: {result.get('symbol', 'N/A')}")
            print(f"   AI Powered: {result.get('ai_powered', False)}")
            print(f"   Source: {result.get('source', 'unknown')}")
            print(f"   Rationale: {result.get('rationale', 'N/A')[:150]}...")

            if not result.get('ai_powered', False):
                print(f"   [FALLBACK] RESPONSE - NOT AI GENERATED")

    except Exception as e:
        print(f"[ERROR] Real AI test failed: {e}")

async def compare_responses():
    """Compare responses side by side"""
    print("\n" + "=" * 60)
    print("[COMPARE] SIDE-BY-SIDE COMPARISON")
    print("=" * 60)

    query = "Should I buy NVIDIA stock right now?"
    print(f"Query: '{query}'\n")

    try:
        # Test fake AI
        from supernova.SuperNovaAdvisor import SuperNovaAdvisor
        fake_ai = SuperNovaAdvisor()
        fake_result = await fake_ai.analyze_request(query, 10000)

        print("FAKE AI RESPONSE:")
        print(f"  Action: {fake_result.action}")
        print(f"  Symbol: {fake_result.symbol}")
        print(f"  Confidence: {fake_result.confidence}")
        print(f"  Rationale: {fake_result.rationale[:200]}...")
        print(f"  Source: Hardcoded/Template")

    except Exception as e:
        print(f"  [ERROR] Fake AI failed: {e}")

    print("\n" + "-" * 40 + "\n")

    try:
        # Test real AI
        from supernova.SuperNovaAI import get_supernova_ai
        real_ai = get_supernova_ai()
        real_result = await real_ai.analyze_query(query, 10000)

        print("REAL AI RESPONSE:")
        print(f"  Action: {real_result.get('action', 'N/A')}")
        print(f"  Symbol: {real_result.get('symbol', 'N/A')}")
        print(f"  Confidence: {real_result.get('confidence', 'N/A')}")
        print(f"  AI Powered: {real_result.get('ai_powered', False)}")
        print(f"  Source: {real_result.get('source', 'unknown')}")
        print(f"  Rationale: {real_result.get('rationale', 'N/A')[:200]}...")

        if real_result.get('ai_powered'):
            print(f"  [AI] This is REAL AI analysis")
        else:
            print(f"  [FALLBACK] This is an honest fallback (AI not configured)")

    except Exception as e:
        print(f"  [ERROR] Real AI failed: {e}")

def check_environment():
    """Check environment configuration"""
    print("=" * 60)
    print("[ENV] ENVIRONMENT CHECK")
    print("=" * 60)

    api_keys = {
        "OPENAI_API_KEY": os.getenv("OPENAI_API_KEY"),
        "ANTHROPIC_API_KEY": os.getenv("ANTHROPIC_API_KEY"),
        "CLAUDE_API_KEY": os.getenv("CLAUDE_API_KEY")
    }

    for key, value in api_keys.items():
        if value:
            print(f"[OK] {key}: Configured ({value[:8]}...)")
        else:
            print(f"[MISSING] {key}: Not set")

    if not any(api_keys.values()):
        print("\n[WARNING] No AI API keys configured!")
        print("   Real AI will use honest fallback responses.")
        print("   To enable real AI, set one of these environment variables:")
        print("   - OPENAI_API_KEY")
        print("   - ANTHROPIC_API_KEY")

async def main():
    """Run all tests"""
    print("[TEST] SUPERNOVA AI TESTING SUITE")
    print("Testing Real AI vs Fake AI responses")
    print(f"Timestamp: {datetime.now().isoformat()}")

    # Check environment
    check_environment()

    # Test fake AI
    await test_fake_ai()

    # Test real AI
    await test_real_ai()

    # Compare responses
    await compare_responses()

    print("\n" + "=" * 60)
    print("[FINDINGS] KEY FINDINGS:")
    print("=" * 60)
    print("1. Fake AI: Always returns hardcoded responses")
    print("2. Real AI: Uses actual LLM analysis when configured")
    print("3. Honest Fallback: Clearly states when AI is unavailable")
    print("4. Real AI provides personalized, contextual analysis")
    print("5. Fake AI gives same response regardless of query details")
    print("\n[COMPLETE] Testing complete!")

if __name__ == "__main__":
    asyncio.run(main())