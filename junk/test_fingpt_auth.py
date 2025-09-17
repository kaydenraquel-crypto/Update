#!/usr/bin/env python3

import httpx
import asyncio
import json
import os

async def test_fingpt_auth():
    """Test FinGPT server authentication"""
    
    url = "https://puke64ng47cq9n-8003.proxy.runpod.net"
    api_key = os.getenv('FINGPT_API_KEY', 'runpod-fingpt-2024')
    
    print(f"Testing FinGPT server: {url}")
    print(f"API Key: {api_key}")
    
    async with httpx.AsyncClient(timeout=30) as client:
        # Test health endpoint (no auth required)
        print("\n1. Testing health endpoint...")
        try:
            response = await client.get(f"{url}/health")
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.json()}")
        except Exception as e:
            print(f"   Error: {e}")
        
        # Test analyze endpoint with auth
        print("\n2. Testing analyze endpoint with auth...")
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {
            "query": "Should I buy Tesla stock?",
            "portfolio_value": 10000
        }
        
        try:
            response = await client.post(f"{url}/analyze", json=data, headers=headers)
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"   Success: {result.get('success', False)}")
                if result.get('success'):
                    print(f"   Recommendation: {result.get('recommendation', {}).get('action', 'N/A')}")
            else:
                print(f"   Error Response: {response.text}")
        except Exception as e:
            print(f"   Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_fingpt_auth())
