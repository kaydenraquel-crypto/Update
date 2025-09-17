#!/usr/bin/env python3
"""
SuperNova Dual-LLM Test Script
==============================

Test the enhanced SuperNova architecture with dual-LLM pipeline:
User → Preprocessor LLM → FinGPT → Formatter LLM → User

This script demonstrates the improved reasoning and conversational capabilities.
"""

import asyncio
import sys
import os
import json
import time
from datetime import datetime

# Add supernova to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'supernova'))

async def test_dual_llm_supernova():
    """Test the SuperNova Dual-LLM Architecture"""
    
    print("🚀 Testing SuperNova Dual-LLM Architecture")
    print("=" * 50)
    
    try:
        from SuperNovaDualLLM import create_supernova_dual_llm
        
        # Create dual-LLM SuperNova instance
        print("🔧 Initializing SuperNova Dual-LLM...")
        supernova = create_supernova_dual_llm(use_local_models=True)
        
        # Initialize LLM components
        print("⚡ Initializing LLM components...")
        initialized = await supernova.initialize_llms()
        
        if not initialized:
            print("❌ LLM initialization failed, testing with fallback mode...")
        else:
            print("✅ All LLM components initialized successfully!")
        
        # Get system status
        print("\n📊 System Status:")
        status = supernova.get_system_status()
        print(json.dumps(status, indent=2))
        
        # Test queries
        test_queries = [
            "What do you think about Tesla stock right now?",
            "I have $5000 to invest and want something safe",
            "Should I buy Bitcoin or Ethereum?",
            "Give me a high-risk crypto play for $1000",
            "What's your opinion on the current market conditions?"
        ]
        
        print(f"\n🧪 Testing {len(test_queries)} queries...")
        print("=" * 50)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n🔍 Test {i}: {query}")
            print("-" * 40)
            
            start_time = time.time()
            
            # Process with dual-LLM architecture
            response = await supernova.process_user_query(
                query,
                context={
                    "portfolio_value": 10000,
                    "risk_tolerance": "moderate",
                    "time_horizon": "medium"
                }
            )
            
            processing_time = (time.time() - start_time) * 1000
            
            if response["success"]:
                rec = response["recommendation"]
                print(f"✅ Success! ({processing_time:.0f}ms)")
                print(f"Architecture: {response.get('architecture', 'unknown')}")
                print(f"Components: {', '.join(response.get('components_used', []))}")
                print()
                print(f"🎯 Action: {rec.get('action', 'N/A')}")
                print(f"💰 Symbol: {rec.get('symbol', 'N/A')}")
                print(f"📈 Confidence: {rec.get('confidence', 0):.1%}")
                print(f"💡 Recommendation:")
                print(f"   {rec.get('rationale', 'No rationale provided')[:200]}...")
                
            else:
                print(f"❌ Failed: {response.get('error', 'Unknown error')}")
            
            print()
            # Small delay between requests
            await asyncio.sleep(1)
        
        print("🎉 Dual-LLM testing completed!")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all required modules are available.")
    except Exception as e:
        print(f"❌ Test failed: {e}")

async def test_api_integration():
    """Test the API integration"""
    
    print("\n🌐 Testing SuperNova Bridge API Integration")
    print("=" * 50)
    
    try:
        import requests
        import json
        
        # Test API status
        print("🔍 Checking SuperNova Bridge status...")
        
        try:
            response = requests.get("http://localhost:8002/supernova/status", timeout=5)
            
            if response.status_code == 200:
                status = response.json()
                print("✅ SuperNova Bridge is running!")
                print(f"Architecture: {status.get('architecture', 'unknown')}")
                print(f"Dual-LLM Enabled: {status.get('dual_llm_enabled', False)}")
                print(f"Version: {status.get('version', 'unknown')}")
                
                # Test a query via API
                print("\n🧪 Testing API query...")
                
                test_data = {
                    "query": "What do you think about Bitcoin right now?",
                    "portfolio_value": 10000
                }
                
                api_response = requests.post(
                    "http://localhost:8002/supernova/analyze",
                    json=test_data,
                    timeout=30
                )
                
                if api_response.status_code == 200:
                    result = api_response.json()
                    if result.get("success"):
                        print("✅ API query successful!")
                        rec = result["recommendation"]
                        print(f"Action: {rec.get('action', 'N/A')}")
                        print(f"Symbol: {rec.get('symbol', 'N/A')}")
                        print(f"Analysis time: {result.get('analysis_time_ms', 0)}ms")
                    else:
                        print(f"❌ API query failed: {result.get('error', 'Unknown')}")
                else:
                    print(f"❌ API request failed: {api_response.status_code}")
                    
            else:
                print(f"❌ SuperNova Bridge not responding: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("❌ Cannot connect to SuperNova Bridge (http://localhost:8002)")
            print("Make sure the bridge is running: python backend/supernova_bridge.py")
            
    except ImportError:
        print("❌ 'requests' library not available. Install with: pip install requests")
    except Exception as e:
        print(f"❌ API test failed: {e}")

def print_architecture_info():
    """Print information about the dual-LLM architecture"""
    
    print("\n🏗️ SuperNova Dual-LLM Architecture")
    print("=" * 50)
    print()
    print("Pipeline Flow:")
    print("1. 👤 User Input → Natural language query")
    print("2. 🧠 Preprocessor LLM → Intent extraction & query formatting")
    print("3. 💰 FinGPT Core → Deep financial analysis")
    print("4. 🎨 Formatter LLM → Conversational response generation")
    print("5. 👤 User Output → Enhanced, natural response")
    print()
    print("Benefits:")
    print("✅ Better natural language understanding")
    print("✅ Context-aware preprocessing")
    print("✅ Domain-specific financial expertise")
    print("✅ Conversational response formatting")
    print("✅ Multi-step reasoning pipeline")
    print("✅ Enhanced user experience")
    print()
    print("Supported LLM Providers:")
    print("🔒 Ollama (Local, Privacy-focused)")
    print("🌐 OpenAI GPT-4 (API-based)")
    print("🌐 Anthropic Claude (API-based)")
    print("🔒 HuggingFace (Local models)")
    print()

async def main():
    """Main test function"""
    
    print_architecture_info()
    
    # Test dual-LLM architecture
    await test_dual_llm_supernova()
    
    # Test API integration
    await test_api_integration()
    
    print("\n🎯 Testing Complete!")
    print("To use the enhanced SuperNova in NovaSuite:")
    print("1. Make sure SuperNova Bridge is running: python backend/supernova_bridge.py")
    print("2. Open NovaSuite and go to the SuperNova AI tab")
    print("3. Chat with the enhanced AI system!")

if __name__ == "__main__":
    asyncio.run(main())
