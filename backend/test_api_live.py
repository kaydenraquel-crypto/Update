#!/usr/bin/env python3

import requests
import json
import time

def test_supernova_api():
    """Test the live SuperNova Bridge API"""
    
    base_url = "http://127.0.0.1:8000"
    
    print("🚀 Testing Live SuperNova Bridge API")
    print("=" * 50)
    
    # Test 1: Check status
    print("\n1️⃣ Checking System Status...")
    try:
        response = requests.get(f"{base_url}/supernova/status")
        if response.status_code == 200:
            status = response.json()
            print("✅ Status Retrieved Successfully!")
            print(f"   Name: {status.get('name', 'N/A')}")
            print(f"   Architecture: {status.get('architecture', 'N/A')}")
            print(f"   Claude-Enhanced: {'✅' if status.get('claude_enhanced_enabled') else '❌'}")
            print(f"   Description: {status.get('description', 'N/A')}")
        else:
            print(f"❌ Status check failed: {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Status check error: {e}")
        return
    
    # Test 2: Demo queries
    print(f"\n2️⃣ Getting Demo Queries...")
    try:
        response = requests.get(f"{base_url}/supernova/demo")
        if response.status_code == 200:
            demo_data = response.json()
            demo_queries = demo_data.get('demo_queries', [])
            print(f"✅ Found {len(demo_queries)} demo queries")
        else:
            print(f"⚠️ Demo queries failed, using defaults")
            demo_queries = [
                "I have $10,000 to invest in tech stocks, what do you recommend?",
                "Should I buy Bitcoin right now?",
                "What's a good dividend stock for retirement?"
            ]
    except Exception as e:
        print(f"⚠️ Demo queries error, using defaults: {e}")
        demo_queries = [
            "I have $10,000 to invest in tech stocks, what do you recommend?",
            "Should I buy Bitcoin right now?",
            "What's a good dividend stock for retirement?"
        ]
    
    # Test 3: Live Analysis
    print(f"\n3️⃣ Testing Live Financial Analysis...")
    print("-" * 40)
    
    for i, query in enumerate(demo_queries[:2], 1):  # Test first 2 queries
        print(f"\n🔍 Test {i}: {query}")
        
        # Prepare request
        request_data = {
            "query": query,
            "portfolio_value": 50000
        }
        
        print("   📤 Sending request...")
        start_time = time.time()
        
        try:
            response = requests.post(
                f"{base_url}/supernova/analyze", 
                json=request_data,
                timeout=60  # 60 second timeout for analysis
            )
            
            processing_time = int((time.time() - start_time) * 1000)
            
            if response.status_code == 200:
                result = response.json()
                
                if result.get("success"):
                    recommendation = result["recommendation"]
                    analysis_time = result.get("analysis_time_ms", processing_time)
                    
                    print(f"   ✅ SUCCESS ({analysis_time}ms)")
                    print(f"   📈 Action: {recommendation.get('action', 'N/A')}")
                    print(f"   💪 Symbol: {recommendation.get('symbol', 'N/A')}")
                    
                    confidence = recommendation.get('confidence', 0)
                    if isinstance(confidence, (int, float)) and confidence > 0:
                        print(f"   🎯 Confidence: {confidence:.1%}")
                    
                    entry_price = recommendation.get('entry_price', 0)
                    if isinstance(entry_price, (int, float)) and entry_price > 0:
                        print(f"   💰 Entry Price: ${entry_price:.2f}")
                    
                    # Show rationale preview
                    rationale = recommendation.get('rationale', '')
                    if rationale:
                        if len(rationale) > 200:
                            rationale_preview = rationale[:200] + "..."
                        else:
                            rationale_preview = rationale
                        print(f"   🧠 Analysis Preview: {rationale_preview}")
                    
                else:
                    print(f"   ❌ Analysis Failed: {result.get('error', 'Unknown error')}")
                    
            else:
                print(f"   ❌ Request Failed: HTTP {response.status_code}")
                print(f"   📄 Response: {response.text[:200]}")
                
        except requests.exceptions.Timeout:
            print(f"   ⏰ Request timed out after 60 seconds")
        except Exception as e:
            print(f"   ❌ Request Error: {e}")
        
        # Wait between requests
        if i < 2:
            print("   ⏳ Waiting 3 seconds...")
            time.sleep(3)
    
    print(f"\n🎉 Live API Testing Complete!")
    print(f"🌐 SuperNova Bridge API is running at: {base_url}")
    print(f"📚 API Documentation: {base_url}/docs")

if __name__ == "__main__":
    test_supernova_api()
