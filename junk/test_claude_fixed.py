#!/usr/bin/env python3

import asyncio
import os
import sys

# Add supernova to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'supernova'))

async def test_claude_only():
    """Test Claude API functionality without FinGPT server"""
    print("🧠 Testing Claude API Only")
    print("=" * 40)
    
    try:
        import anthropic
        
        claude_api_key = os.getenv('CLAUDE_API_KEY', '')
        if not claude_api_key:
            print("❌ Claude API key not found")
            return
        
        print(f"🔧 Claude API Key: ✅ Set")
        
        # Test Claude connection directly
        print("\n🧪 Testing Claude connection...")
        client = anthropic.Anthropic(api_key=claude_api_key)
        
        test_message = await client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=100,
            messages=[{
                "role": "user", 
                "content": "Hello! Can you give me a brief investment tip in 1-2 sentences?"
            }]
        )
        
        if test_message and test_message.content:
            response_text = test_message.content[0].text
            print(f"✅ Claude Response: {response_text}")
            print("\n🎉 Claude API is working correctly!")
            
            # Test financial query
            print("\n💰 Testing financial query...")
            financial_query = await client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=300,
                messages=[{
                    "role": "user",
                    "content": """As SuperNova, a billionaire AI trading advisor, provide a brief trading recommendation for someone asking: "I have $10,000 to invest in tech stocks, what do you recommend?" Keep it conversational and under 200 words."""
                }]
            )
            
            if financial_query and financial_query.content:
                financial_response = financial_query.content[0].text
                print(f"📈 Financial Response: {financial_response}")
                print("\n✅ Claude can handle financial queries!")
        
        return True
        
    except ImportError:
        print("❌ Anthropic package not installed. Run: pip install anthropic")
        return False
    except Exception as e:
        print(f"❌ Claude test failed: {e}")
        return False

if __name__ == "__main__":
    asyncio.run(test_claude_only())
