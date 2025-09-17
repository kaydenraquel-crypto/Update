#!/usr/bin/env python3

import httpx
import asyncio
import os

async def debug_fingpt_auth():
    """Debug FinGPT authentication with various approaches"""
    
    url = "https://puke64ng47cq9n-8003.proxy.runpod.net"
    api_key = os.getenv('FINGPT_API_KEY', '')
    
    print(f"🔍 Debugging FinGPT Authentication")
    print(f"Server: {url}")
    print(f"API Key: {api_key}")
    print()
    
    async with httpx.AsyncClient(timeout=30) as client:
        
        # Test 1: Standard Bearer token
        print("1️⃣ Testing standard Bearer token...")
        headers1 = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {"query": "test", "portfolio_value": 10000}
        
        try:
            response = await client.post(f"{url}/analyze", json=data, headers=headers1)
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text[:200]}")
        except Exception as e:
            print(f"   Error: {e}")
        
        print()
        
        # Test 2: Different header formats
        print("2️⃣ Testing alternative header formats...")
        
        alt_headers = [
            {"Authorization": f"Token {api_key}", "Content-Type": "application/json"},
            {"Authorization": f"ApiKey {api_key}", "Content-Type": "application/json"},
            {"X-API-Key": api_key, "Content-Type": "application/json"},
            {"API-Key": api_key, "Content-Type": "application/json"},
        ]
        
        for i, headers in enumerate(alt_headers, 1):
            print(f"   Trying format {i}: {list(headers.keys())}")
            try:
                response = await client.post(f"{url}/analyze", json=data, headers=headers)
                print(f"      Status: {response.status_code}")
                if response.status_code != 401:
                    print(f"      🎉 SUCCESS! Response: {response.text[:100]}")
                    return headers
                else:
                    print(f"      Still 401")
            except Exception as e:
                print(f"      Error: {e}")
        
        print()
        
        # Test 3: Check what the server expects by examining error details
        print("3️⃣ Testing without auth to see server response...")
        try:
            response = await client.post(f"{url}/analyze", json=data)
            print(f"   Status: {response.status_code}")
            print(f"   Response: {response.text}")
        except Exception as e:
            print(f"   Error: {e}")

if __name__ == "__main__":
    asyncio.run(debug_fingpt_auth())
