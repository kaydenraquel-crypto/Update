#!/usr/bin/env python3

import asyncio
import os
import sys
import time

# Add supernova to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'supernova'))

async def test_claude_enhanced_supernova():
    """Test Claude-Enhanced SuperNova system"""
    print("🚀 Testing Claude-Enhanced SuperNova System")
    print("=" * 55)
    
    try:
        from SuperNovaClaudeEnhanced import create_claude_enhanced_supernova
        
        # Configuration
        claude_api_key = os.getenv('CLAUDE_API_KEY', '')
        
        print(f"🔧 Configuration:")
        print(f"   Claude API Key: {'✅ Set' if claude_api_key else '❌ Not Set'}")
        print(f"   Model: Claude Sonnet 4")
        print(f"   Architecture: Claude-Enhanced SuperNova")
        print()
        
        # Initialize Claude-Enhanced SuperNova
        print("🌟 Initializing Claude-Enhanced SuperNova...")
        supernova = await create_claude_enhanced_supernova(claude_api_key=claude_api_key)
        
        # Get system status
        status = supernova.get_system_status()
        print("📊 System Status:")
        print(f"   Architecture: {status['architecture']}")
        print(f"   Version: {status['version']}")
        
        components = status.get('components', {})
        for name, info in components.items():
            status_emoji = "✅" if info['status'] == 'active' else "❌"
            print(f"   {name}: {status_emoji} {info['status']} ({info.get('model', 'N/A')})")
        
        print()
        
        # Test queries
        test_queries = [
            "I have $10,000 to invest in tech stocks, what do you recommend?",
            "What's your opinion on Bitcoin for a long-term hold?",
            "I want to diversify my portfolio, suggest 3 different assets",
            "Should I buy Tesla stock right now?"
        ]
        
        print("💬 Testing Claude-Enhanced Financial Analysis...")
        print("-" * 50)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n🔍 Test {i}: {query}")
            
            start_time = time.time()
            
            try:
                result = await supernova.analyze_query(
                    user_query=query,
                    portfolio_value=50000
                )
                
                processing_time = int((time.time() - start_time) * 1000)
                
                if result.get("success"):
                    recommendation = result["recommendation"]
                    components_used = result.get("components_used", [])
                    
                    print(f"✅ Success ({processing_time}ms)")
                    print(f"🔧 Components: {', '.join(components_used)}")
                    print(f"📈 Action: {recommendation.get('action', 'N/A')}")
                    print(f"💪 Symbol: {recommendation.get('symbol', 'N/A')}")
                    
                    confidence = recommendation.get('confidence', 0)
                    if isinstance(confidence, (int, float)) and confidence > 0:
                        print(f"🎯 Confidence: {confidence:.1%}")
                    
                    entry_price = recommendation.get('entry_price', 0)
                    if isinstance(entry_price, (int, float)) and entry_price > 0:
                        print(f"💰 Entry Price: ${entry_price:.2f}")
                    
                    # Show first 300 chars of rationale
                    rationale = recommendation.get('rationale', '')
                    if isinstance(rationale, dict):
                        rationale = str(rationale)
                    
                    if len(rationale) > 300:
                        rationale = rationale[:300] + "..."
                    
                    print(f"🧠 Analysis: {rationale}")
                    
                else:
                    print(f"❌ Failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Exception: {e}")
            
            # Wait between requests
            if i < len(test_queries):
                print("⏳ Waiting 2 seconds...")
                await asyncio.sleep(2)
        
        print(f"\n🎉 Claude-Enhanced SuperNova testing complete!")
        print(f"📈 Conversation history: {len(supernova.conversation_history)} queries")
        
        # Show capabilities
        capabilities = status.get('capabilities', [])
        if capabilities:
            print("\n🌟 System Capabilities:")
            for capability in capabilities:
                print(f"   • {capability}")
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Make sure SuperNovaClaudeEnhanced.py is in the supernova/ directory")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_claude_enhanced_supernova())
