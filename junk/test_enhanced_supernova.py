"""
Test Script for Enhanced SuperNova System
==========================================

This script tests the complete Enhanced SuperNova pipeline:
Claude (Preprocessing) → Remote FinGPT → Claude (Formatting) → Response

Run this to verify your setup works correctly.
"""

import asyncio
import json
import os
import sys
import time
from datetime import datetime

# Add supernova to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'supernova'))

async def test_enhanced_supernova():
    """Test the Enhanced SuperNova system"""
    
    print("🚀 Testing Enhanced SuperNova System")
    print("=" * 50)
    
    try:
        from SuperNovaEnhanced import create_enhanced_supernova
        
        # Configuration
        claude_api_key = os.getenv('CLAUDE_API_KEY', '')
        remote_fingpt_url = os.getenv('REMOTE_FINGPT_URL', 'https://puke64ng47cq9n-8003.proxy.runpod.net')
        fingpt_api_key = os.getenv('FINGPT_API_KEY', '')
        
        print(f"🔧 Configuration:")
        print(f"   Claude API Key: {'✅ Set' if claude_api_key else '❌ Not Set'}")
        print(f"   Remote FinGPT URL: {remote_fingpt_url}")
        print(f"   FinGPT API Key: {'✅ Set' if fingpt_api_key else '❌ Not Set'}")
        print()
        
        # Initialize Enhanced SuperNova
        print("🌟 Initializing Enhanced SuperNova...")
        supernova = await create_enhanced_supernova(
            claude_api_key=claude_api_key,
            remote_fingpt_url=remote_fingpt_url,
            fingpt_api_key=fingpt_api_key
        )
        
        # Get system status
        status = supernova.get_system_status()
        print("📊 System Status:")
        print(f"   Architecture: {status['architecture']}")
        print(f"   Version: {status['version']}")
        
        components = status.get('components', {})
        for name, info in components.items():
            status_emoji = "✅" if info['status'] == 'active' else "❌"
            print(f"   {name}: {status_emoji} {info['status']}")
        
        print()
        
        # Test queries
        test_queries = [
            "I have $10,000 to invest in tech stocks, what do you recommend?",
            "What's your opinion on Bitcoin for a long-term hold?",
            "I want to diversify my portfolio, suggest 3 different assets",
            "Should I buy Tesla stock right now?"
        ]
        
        print("💬 Testing Enhanced Queries...")
        print("-" * 30)
        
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
                    print(f"🎯 Confidence: {recommendation.get('confidence', 0):.1%}")
                    print(f"💰 Entry Price: ${recommendation.get('entry_price', 0):.2f}")
                    
                    # Show first 200 chars of rationale
                    rationale = recommendation.get('rationale', '')
                    if isinstance(rationale, dict):
                        rationale = str(rationale)
                    
                    if len(rationale) > 200:
                        rationale = rationale[:200] + "..."
                    
                    print(f"🧠 Rationale: {rationale}")
                    
                else:
                    print(f"❌ Failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Exception: {e}")
            
            # Wait between requests
            if i < len(test_queries):
                print("⏳ Waiting 2 seconds...")
                await asyncio.sleep(2)
        
        print(f"\n🎉 Enhanced SuperNova testing complete!")
        print(f"📈 Conversation history: {len(supernova.conversation_history)} queries")
        
        # Cleanup
        await supernova.cleanup()
        
    except ImportError as e:
        print(f"❌ Import Error: {e}")
        print("💡 Make sure SuperNovaEnhanced.py is in the supernova/ directory")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

async def test_bridge_integration():
    """Test Enhanced SuperNova through the bridge API"""
    
    print("\n" + "=" * 50)
    print("🌉 Testing SuperNova Bridge Integration")
    print("=" * 50)
    
    try:
        # Add backend to path
        sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))
        
        from supernova_bridge import SuperNovaService
        
        # Initialize service with Enhanced SuperNova enabled
        print("🚀 Initializing SuperNova Service...")
        service = SuperNovaService(
            use_enhanced=True,
            use_dual_llm=True,
            use_local_models=True
        )
        
        # Get status
        status = service.get_status()
        print("📊 Service Status:")
        print(f"   Available: {status.get('available', False)}")
        print(f"   Architecture: {status.get('architecture', 'unknown')}")
        print(f"   Enhanced Enabled: {status.get('enhanced_enabled', False)}")
        print(f"   Dual-LLM Enabled: {status.get('dual_llm_enabled', False)}")
        
        # Test recommendation
        print("\n💬 Testing Bridge Recommendation...")
        
        test_query = "I want to invest $5000 in growth stocks, what do you suggest?"
        
        start_time = time.time()
        response = await service.get_recommendation(
            query=test_query,
            portfolio_value=25000
        )
        processing_time = int((time.time() - start_time) * 1000)
        
        if response.success:
            print(f"✅ Bridge test successful ({processing_time}ms)")
            rec = response.recommendation
            
            if isinstance(rec, dict):
                print(f"📈 Action: {rec.get('action', 'N/A')}")
                print(f"💰 Symbol: {rec.get('symbol', 'N/A')}")
                print(f"🎯 Confidence: {rec.get('confidence', 0):.1%}")
                
                rationale = rec.get('rationale', '')
                if len(str(rationale)) > 150:
                    rationale = str(rationale)[:150] + "..."
                print(f"🧠 Rationale: {rationale}")
            else:
                print(f"📋 Recommendation: {rec}")
        else:
            print(f"❌ Bridge test failed: {response.error}")
            
    except Exception as e:
        print(f"❌ Bridge test failed: {e}")
        import traceback
        traceback.print_exc()

def show_setup_instructions():
    """Show setup instructions for Enhanced SuperNova"""
    
    print("\n" + "=" * 60)
    print("🛠️  ENHANCED SUPERNOVA SETUP INSTRUCTIONS")
    print("=" * 60)
    
    print("\n1️⃣ Get Claude API Key:")
    print("   • Visit: https://console.anthropic.com/")
    print("   • Create an account and get your API key")
    print("   • Set environment variable: CLAUDE_API_KEY=your_key_here")
    
    print("\n2️⃣ Install Required Packages:")
    print("   pip install anthropic httpx")
    
    print("\n3️⃣ Optional - Remote FinGPT Server:")
    print("   • Deploy fingpt_remote_server.py on your GPU server")
    print("   • Set environment variable: REMOTE_FINGPT_URL=http://your-server:8003")
    print("   • If not set, will fallback to local FinGPT")
    
    print("\n4️⃣ Architecture Overview:")
    print("   🧠 Claude (Preprocessing) → 💰 FinGPT (Analysis) → 🎨 Claude (Formatting)")
    print("   • Best of both worlds: Natural language + Financial expertise")
    print("   • Automatic fallbacks if components unavailable")
    
    print("\n5️⃣ Environment Variables:")
    print("   export CLAUDE_API_KEY='your-claude-api-key'")
    print("   export REMOTE_FINGPT_URL='http://localhost:8003'  # Optional")
    
    print("\n🚀 Ready to test? Run this script again!")

if __name__ == "__main__":
    # Check if environment is set up
    claude_key = os.getenv('CLAUDE_API_KEY', '')
    
    if not claude_key:
        print("⚠️  Claude API key not found in environment")
        show_setup_instructions()
    else:
        print("✅ Claude API key found, running tests...")
        
        async def run_all_tests():
            await test_enhanced_supernova()
            await test_bridge_integration()
        
        asyncio.run(run_all_tests())
