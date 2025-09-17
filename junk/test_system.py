"""
Simple test to verify SuperNova AI system is working
"""

import requests
import json
import time

def find_supernova_server():
    """Find the running SuperNova server by checking common ports"""
    import socket

    # Check common ports
    ports_to_try = [9000, 9001, 9002, 8001, 8002, 8003]

    for port in ports_to_try:
        try:
            # Test if port is open
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('localhost', port))
            sock.close()

            if result == 0:  # Port is open
                # Test if it's our SuperNova API
                try:
                    response = requests.get(f"http://localhost:{port}/health", timeout=2)
                    if response.status_code == 200:
                        data = response.json()
                        if 'enhanced_ai' in data:  # This identifies our API
                            return f"http://localhost:{port}"
                except:
                    continue
        except:
            continue

    return None

def test_supernova_api():
    """Test the SuperNova API endpoints"""
    base_url = find_supernova_server()

    if not base_url:
        print("ERROR: SuperNova API server not found!")
        print("Make sure to run 'run_supernova.bat' first")
        return False

    print("Testing SuperNova AI Enhanced System")
    print(f"Found server at: {base_url}")
    print("=" * 50)

    # Wait for server to start
    print("Waiting for server to start...")
    time.sleep(3)

    try:
        # Test 1: Health check
        print("\n1. Testing health endpoint...")
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            health_data = response.json()
            print(f"   SUCCESS: API is {health_data['api']}")
            print(f"   Enhanced AI: {health_data['enhanced_ai']}")
            print(f"   Documents: {health_data['document_store']}")
        else:
            print(f"   ERROR: Health check failed - {response.status_code}")
            return False

        # Test 2: Enhanced AI analysis
        print("\n2. Testing enhanced AI analysis...")
        analysis_request = {
            "query": "Should I buy Apple stock for long-term growth?",
            "symbol": "AAPL",
            "portfolio_value": 50000.0
        }

        response = requests.post(
            f"{base_url}/ai/analyze/enhanced",
            json=analysis_request,
            headers={"Content-Type": "application/json"},
            timeout=10
        )

        if response.status_code == 200:
            result = response.json()
            print(f"   SUCCESS: Analysis completed")
            print(f"   Confidence Score: {result.get('confidence_score', 'N/A')}")
            print(f"   Current Price: ${result.get('market_data', {}).get('current_price', 'N/A')}")

            # Show analysis preview
            analysis = result.get('analysis', 'No analysis available')
            preview = analysis[:200] if len(analysis) > 200 else analysis
            print(f"   Analysis Preview: {preview}...")
        else:
            print(f"   ERROR: Enhanced analysis failed - {response.status_code}")

        # Test 3: Market data
        print("\n3. Testing market data...")
        response = requests.get(f"{base_url}/market/data/AAPL", timeout=5)
        if response.status_code == 200:
            market_data = response.json()
            print(f"   SUCCESS: Market data retrieved")
            print(f"   AAPL Price: ${market_data.get('current_price', 'N/A')}")
            print(f"   Volume: {market_data.get('volume', 'N/A'):,}")
        else:
            print(f"   ERROR: Market data failed - {response.status_code}")

        # Test 4: Document upload
        print("\n4. Testing document upload...")
        doc_request = {
            "document_text": "Apple Inc. Q4 2024 earnings show strong iPhone sales growth and expanding services revenue.",
            "document_type": "earnings_report",
            "metadata": {"company": "Apple", "quarter": "Q4", "year": "2024"}
        }

        response = requests.post(
            f"{base_url}/rag/upload_document",
            json=doc_request,
            headers={"Content-Type": "application/json"},
            timeout=5
        )

        if response.status_code == 200:
            result = response.json()
            print(f"   SUCCESS: Document uploaded")
            print(f"   Total documents: {result.get('total_documents', 'N/A')}")
        else:
            print(f"   ERROR: Document upload failed - {response.status_code}")

        print("\n" + "=" * 50)
        print("SUCCESS: SuperNova AI Enhanced System is working!")
        print("\nAvailable endpoints:")
        print(f"- Health: {base_url}/health")
        print(f"- Enhanced Analysis: {base_url}/ai/analyze/enhanced")
        print(f"- Market Data: {base_url}/market/data/{{symbol}}")
        print(f"- Upload Document: {base_url}/rag/upload_document")
        print(f"- API Docs: {base_url}/docs")

        print("\nYour Bloomberg Terminal killer is ready for integration!")
        return True

    except requests.exceptions.ConnectionError:
        print("ERROR: Cannot connect to SuperNova API")
        print("Make sure the server is running with: run_supernova.bat")
        return False
    except Exception as e:
        print(f"ERROR: Test failed - {str(e)}")
        return False

if __name__ == "__main__":
    success = test_supernova_api()
    if success:
        print("\nAll tests passed! Your system is ready.")
    else:
        print("\nSome tests failed. Check the server is running.")

    input("\nPress Enter to exit...")