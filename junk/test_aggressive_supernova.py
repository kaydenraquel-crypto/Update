#!/usr/bin/env python3

import asyncio
import os
import sys
import time

# Add supernova to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'supernova'))

async def test_aggressive_supernova():
    """Test the new aggressive SuperNova personality with different risk levels"""
    print("🚀 Testing Aggressive SuperNova Risk-Adaptive System")
    print("=" * 60)
    
    try:
        from SuperNovaClaudeEnhanced import create_claude_enhanced_supernova
        
        # Configuration
        claude_api_key = os.getenv('CLAUDE_API_KEY', '')
        if not claude_api_key:
            print("❌ Claude API key not found")
            return
        
        print(f"🔧 Configuration:")
        print(f"   Claude API Key: ✅ Set")
        print(f"   Model: Claude Sonnet 4 (Aggressive Mode)")
        print()
        
        # Initialize SuperNova
        print("🌟 Initializing Aggressive SuperNova...")
        supernova = await create_claude_enhanced_supernova(claude_api_key=claude_api_key)
        
        # Test queries with different risk levels
        test_scenarios = [
            {
                "risk_level": "🔥 HIGH-RISK", 
                "query": "I want to YOLO $5000 into something with massive upside potential - give me your most aggressive play",
                "expected": "Should recommend volatile crypto, options, or penny stocks"
            },
            {
                "risk_level": "⚡ CRYPTO AGGRESSIVE", 
                "query": "What's the most volatile crypto with 10x potential right now?",
                "expected": "Should recommend high-risk altcoins or new projects"
            },
            {
                "risk_level": "📊 MODERATE AGGRESSIVE", 
                "query": "I have $2000 to invest in growth stocks with good upside",
                "expected": "Should recommend growth stocks with decent risk"
            },
            {
                "risk_level": "💼 SLIGHTLY CONSERVATIVE", 
                "query": "I want a safe dividend stock for my retirement portfolio",
                "expected": "Should still be profitable but less aggressive"
            }
        ]
        
        print("💬 Testing Risk-Adaptive Personality...")
        print("-" * 50)
        
        for i, scenario in enumerate(test_scenarios, 1):
            print(f"\n🎯 Scenario {i} [{scenario['risk_level']}]:")
            print(f"Query: {scenario['query']}")
            print(f"Expected: {scenario['expected']}")
            print()
            
            start_time = time.time()
            
            try:
                result = await supernova.analyze_query(
                    user_query=scenario['query'],
                    portfolio_value=50000
                )
                
                processing_time = int((time.time() - start_time) * 1000)
                
                if result.get("success"):
                    recommendation = result["recommendation"]
                    
                    print(f"   ✅ SUCCESS ({processing_time}ms)")
                    print(f"   📈 Action: {recommendation.get('action', 'N/A')}")
                    print(f"   💪 Symbol: {recommendation.get('symbol', 'N/A')}")
                    print(f"   🏷️ Asset Class: {recommendation.get('asset_class', 'N/A')}")
                    
                    confidence = recommendation.get('confidence', 0)
                    if isinstance(confidence, (int, float)) and confidence > 0:
                        print(f"   🎯 Confidence: {confidence:.1%}")
                    
                    expected_return = recommendation.get('expected_return', 0)
                    if isinstance(expected_return, (int, float)) and expected_return > 0:
                        print(f"   🚀 Expected Return: {expected_return:.1%}")
                    
                    entry_price = recommendation.get('entry_price', 0)
                    if isinstance(entry_price, (int, float)) and entry_price > 0:
                        print(f"   💰 Entry Price: ${entry_price:.2f}")
                    
                    # Show personality/aggressiveness in rationale
                    rationale = recommendation.get('rationale', '')
                    if rationale:
                        if len(rationale) > 300:
                            rationale_preview = rationale[:300] + "..."
                        else:
                            rationale_preview = rationale
                        print(f"   🧠 SuperNova Says: {rationale_preview}")
                    
                else:
                    print(f"   ❌ Failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"   ❌ Exception: {e}")
            
            # Wait between requests
            if i < len(test_scenarios):
                print("   ⏳ Waiting 3 seconds...")
                await asyncio.sleep(3)
        
        print(f"\n🎉 Aggressive SuperNova Testing Complete!")
        print("🔥 SuperNova should now adapt from conservative to YOLO-level aggressive based on user queries!")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Make sure SuperNovaClaudeEnhanced.py is updated")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_aggressive_supernova())
