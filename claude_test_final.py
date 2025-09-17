#!/usr/bin/env python3

import asyncio
import os
import sys

async def test_claude_with_correct_model():
    """Test Claude API with the correct current model"""
    print("🧠 Testing Claude API")
    print("=" * 40)
    
    try:
        import anthropic
        
        claude_api_key = os.getenv('CLAUDE_API_KEY', '')
        if not claude_api_key:
            print("❌ Claude API key not found")
            return False
        
        print(f"🔧 Claude API Key: ✅ Set")
        
        # Test Claude connection with latest model
        print("\n🧪 Testing Claude connection...")
        client = anthropic.Anthropic(api_key=claude_api_key)
        
        # Try the newest model first
        models_to_try = [
            "claude-3-5-sonnet-20241022",
            "claude-3-5-sonnet-20240620",
            "claude-3-sonnet-20240229",
            "claude-3-haiku-20240307"
        ]
        
        for model in models_to_try:
            print(f"   Trying model: {model}")
            try:
                test_message = await client.messages.create(
                    model=model,
                    max_tokens=100,
                    messages=[{
                        "role": "user", 
                        "content": "Hello! Respond with just 'Hello from Claude' to test the connection."
                    }]
                )
                
                if test_message and test_message.content:
                    response_text = test_message.content[0].text
                    print(f"   ✅ SUCCESS with {model}: {response_text}")
                    
                    # Test financial query with working model
                    print(f"\n💰 Testing financial query with {model}...")
                    financial_query = await client.messages.create(
                        model=model,
                        max_tokens=300,
                        messages=[{
                            "role": "user",
                            "content": "As a financial advisor, give a brief investment tip for tech stocks in under 100 words."
                        }]
                    )
                    
                    if financial_query and financial_query.content:
                        financial_response = financial_query.content[0].text
                        print(f"📈 Financial Response: {financial_response}")
                        print(f"\n🎉 Claude API is working with model: {model}")
                        return model
                        
            except Exception as model_error:
                print(f"   ❌ Failed with {model}: {str(model_error)[:100]}")
                continue
        
        print("\n❌ None of the Claude models worked")
        return False
        
    except ImportError:
        print("❌ Anthropic package not installed. Run: pip install anthropic")
        return False
    except Exception as e:
        print(f"❌ Claude test failed: {e}")
        return False

if __name__ == "__main__":
    result = asyncio.run(test_claude_with_correct_model())
    if result:
        print(f"\n✅ Use this model in your configuration: {result}")
    else:
        print("\n❌ Need to check Claude API key or model availability")
