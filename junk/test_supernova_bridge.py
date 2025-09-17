#!/usr/bin/env python3
"""
Test script for SuperNova Bridge
"""

import asyncio
import requests
import json
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from supernova_bridge import SuperNovaService
    print("✅ SuperNova Bridge imported successfully")
except ImportError as e:
    print(f"❌ Failed to import SuperNova Bridge: {e}")
    sys.exit(1)

async def test_supernova_service():
    """Test SuperNova service directly"""
    
    print("🧪 Testing SuperNova Service...")
    
    # Create service instance
    service = SuperNovaService()
    
    # Check status
    status = service.get_status()
    print(f"📊 SuperNova Status: {status}")
    
    if not status.get('available', False):
        print("❌ SuperNova not available, skipping tests")
        return
    
    # Test queries
    test_queries = [
        "I want to invest $100 in high-risk crypto, what do you recommend?",
        "Give me a conservative stock pick for $500"
    ]
    
    for query in test_queries:
        print(f"\n🔍 Testing query: '{query}'")
        
        try:
            response = await service.get_recommendation(query, portfolio_value=5000)
            
            if response.success:
                rec = response.recommendation
                print(f"✅ Success! Recommendation:")
                print(f"   Action: {rec['action']} {rec['symbol']}")
                print(f"   Entry: ${rec['entry_price']:.2f}")
                print(f"   Target: ${rec['target_price']:.2f}")
                print(f"   Confidence: {rec['confidence']:.1%}")
                print(f"   Analysis Time: {response.analysis_time_ms}ms")
            else:
                print(f"❌ Failed: {response.error}")
                
        except Exception as e:
            print(f"❌ Exception: {str(e)}")
    
    print("\n🎉 SuperNova Service tests completed!")

def test_http_endpoint():
    """Test HTTP endpoint if running"""
    
    print("\n🌐 Testing HTTP endpoint (if available)...")
    
    try:
        # Test status endpoint
        response = requests.get("http://localhost:8002/supernova/status", timeout=2)
        if response.status_code == 200:
            print("✅ HTTP endpoint is running!")
            print(f"Status: {response.json()}")
            
            # Test analysis endpoint
            test_request = {
                "query": "I want to invest $100 in crypto",
                "portfolio_value": 5000
            }
            
            analysis_response = requests.post(
                "http://localhost:8002/supernova/analyze", 
                json=test_request,
                timeout=10
            )
            
            if analysis_response.status_code == 200:
                result = analysis_response.json()
                if result['success']:
                    rec = result['recommendation']
                    print(f"✅ Analysis successful: {rec['action']} {rec['symbol']}")
                else:
                    print(f"❌ Analysis failed: {result['error']}")
            else:
                print(f"❌ HTTP analysis failed: {analysis_response.status_code}")
        else:
            print(f"❌ HTTP endpoint not responding: {response.status_code}")
            
    except requests.exceptions.RequestException:
        print("ℹ️ HTTP endpoint not running (this is expected)")

if __name__ == "__main__":
    print("🌟 SuperNova Bridge Test Suite")
    print("=" * 50)
    
    # Test service directly
    asyncio.run(test_supernova_service())
    
    # Test HTTP endpoint 
    test_http_endpoint()
    
    print("\n🏁 All tests completed!")
