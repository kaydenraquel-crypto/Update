#!/usr/bin/env python3

import httpx
import asyncio
import os

async def test_api_key(url, api_key, description):
    """Test a specific API key"""
    print(f"\nTesting {description}: {api_key}")
    
    async with httpx.AsyncClient(timeout=10) as client:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}"
        }
        
        data = {"query": "test", "portfolio_value": 10000}
        
        try:
            response = await client.post(f"{url}/analyze", json=data, headers=headers)
            print(f"   Status: {response.status_code}")
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ SUCCESS! API key is valid")
                return api_key
            else:
                print(f"   ❌ Failed: {response.text[:100]}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    return None

async def find_correct_api_key():
    """Try to find the correct API key"""
    url = "https://puke64ng47cq9n-8003.proxy.runpod.net"
    
    # Common API key patterns to try
    api_keys_to_try = [
        ("Current env var", os.getenv('FINGPT_API_KEY', 'runpod-fingpt-2024')),
        ("Default server key", "runpod-fingpt-2024"),
        ("RunPod pattern", "runpod-api-key"),
        ("Simple key", "api-key"),
        ("Nova pattern", "nova-fingpt-2024"),
        ("Test key", "test-key"),
        ("Demo key", "demo"),
        ("Development key", "dev"),
        ("Default", "default"),
        ("Empty", ""),
        ("Generic", "fingpt-server-key"),
    ]
    
    print(f"🔍 Searching for correct API key for: {url}")
    
    for description, api_key in api_keys_to_try:
        result = await test_api_key(url, api_key, description)
        if result:
            print(f"\n🎉 FOUND WORKING API KEY: {result}")
            return result
    
    print(f"\n❌ No working API key found from the tested patterns")
    print(f"💡 You may need to check your RunPod deployment logs or configuration")
    return None

if __name__ == "__main__":
    asyncio.run(find_correct_api_key())
