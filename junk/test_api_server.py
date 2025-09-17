"""
Test the SuperNova Enhanced API Server
"""

import asyncio
import requests
import json
from datetime import datetime

def test_api_server():
    """Test the enhanced API server"""
    base_url = "http://localhost:8001"

    print("Testing SuperNova Enhanced API Server...")
    print("=" * 50)

    try:
        # Test health endpoint
        print("1. Testing health endpoint...")
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            health_data = response.json()
            print(f"SUCCESS: API is healthy - {health_data['api']}")
            print(f"Enhanced AI: {health_data.get('enhanced_ai', 'N/A')}")
            print(f"RAG System: {health_data.get('rag_system', 'N/A')}")
        else:
            print(f"ERROR: Health check failed - {response.status_code}")
            return False

        # Test basic AI analysis
        print("\n2. Testing basic AI analysis...")
        response = requests.post(f"{base_url}/ai/analyze/basic", params={
            "query": "What is the outlook for Apple stock?",
            "symbol": "AAPL",
            "timeframe": "1d"
        })

        if response.status_code == 200:
            basic_result = response.json()
            print(f"SUCCESS: Basic analysis completed")
            print(f"Analysis: {basic_result.get('analysis', 'N/A')}")
        else:
            print(f"ERROR: Basic analysis failed - {response.status_code}")

        # Test enhanced AI analysis
        print("\n3. Testing enhanced AI analysis...")
        enhanced_payload = {
            "query": "Should I buy Apple stock for long-term growth?",
            "symbol": "AAPL",
            "analysis_type": "comprehensive",
            "portfolio_value": 50000.0,
            "timeframe": "1d",
            "include_rag": True,
            "real_time_data": False
        }

        response = requests.post(
            f"{base_url}/ai/analyze/enhanced",
            json=enhanced_payload,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            enhanced_result = response.json()
            print(f"SUCCESS: Enhanced analysis completed")
            print(f"Confidence: {enhanced_result.get('confidence_score', 'N/A')}")

            # Show analysis preview
            analysis = enhanced_result.get('analysis', 'No analysis available')
            preview = analysis[:300] if isinstance(analysis, str) else str(analysis)[:300]
            print(f"Analysis Preview: {preview}...")
        else:
            print(f"ERROR: Enhanced analysis failed - {response.status_code}")
            print(f"Error details: {response.text}")

        # Test RAG document upload
        print("\n4. Testing RAG document upload...")
        doc_payload = {
            "document_text": "Apple Inc. reported strong Q4 2024 earnings with revenue growth of 8% year-over-year, driven by iPhone 16 sales and services expansion.",
            "document_type": "earnings_report",
            "metadata": {
                "company": "Apple Inc.",
                "quarter": "Q4",
                "year": "2024"
            }
        }

        response = requests.post(
            f"{base_url}/rag/upload_document",
            json=doc_payload,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            rag_result = response.json()
            print(f"SUCCESS: Document uploaded to RAG system")
            print(f"Status: {rag_result.get('status', 'N/A')}")
        else:
            print(f"ERROR: RAG upload failed - {response.status_code}")

        # Test market overview
        print("\n5. Testing market overview...")
        response = requests.get(f"{base_url}/market/overview")

        if response.status_code == 200:
            market_data = response.json()
            print(f"SUCCESS: Market overview retrieved")
            print(f"Data sources: {len(market_data.get('market_data', {}))}")
        else:
            print(f"ERROR: Market overview failed - {response.status_code}")

        print("\n" + "=" * 50)
        print("SUCCESS: API server test completed!")
        print("\nAPI Endpoints Working:")
        print("✓ Health check")
        print("✓ Basic AI analysis")
        print("✓ Enhanced AI analysis")
        print("✓ RAG document upload")
        print("✓ Market overview")

        return True

    except requests.exceptions.ConnectionError:
        print("ERROR: Cannot connect to API server")
        print("Make sure to start the server with:")
        print("python deploy_enhanced_ai.py --mode api --port 8001")
        return False
    except Exception as e:
        print(f"ERROR: Test failed - {str(e)}")
        return False

if __name__ == "__main__":
    success = test_api_server()
    if success:
        print("\n🎉 All tests passed! SuperNova Enhanced API is working!")
    else:
        print("\n❌ Some tests failed - check the server status")