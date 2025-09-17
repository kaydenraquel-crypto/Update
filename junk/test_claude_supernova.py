#!/usr/bin/env python3

import asyncio
import os
import sys
import time

# Add supernova to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'supernova'))

async def test_claude_supernova():
    """Test Claude-only SuperNova functionality"""
    print("🧠 Testing Claude-Only SuperNova")
    print("=" * 50)
    
    try:
        import anthropic
        
        claude_api_key = os.getenv('CLAUDE_API_KEY', '')
        if not claude_api_key:
            print("❌ Claude API key not found")
            return
        
        print(f"🔧 Configuration:")
        print(f"   Claude API Key: ✅ Set")
        print(f"   Mode: Claude-Only Financial Analysis")
        print()
        
        client = anthropic.Anthropic(api_key=claude_api_key)
        
        # Test queries for financial analysis
        test_queries = [
            "I have $10,000 to invest in tech stocks, what do you recommend?",
            "What's your opinion on Bitcoin for a long-term hold?", 
            "I want to diversify my portfolio, suggest 3 different assets",
            "Should I buy Tesla stock right now?"
        ]
        
        print("💬 Testing Claude Financial Analysis...")
        print("-" * 40)
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n🔍 Test {i}: {query}")
            
            start_time = time.time()
            
            try:
                # Use Claude directly for financial analysis
                financial_prompt = f"""You are SuperNova, a billionaire-level AI trading advisor with decades of experience. 
                
User Query: "{query}"
Portfolio Value: $50,000

Provide a comprehensive financial analysis and recommendation that includes:
1. Your recommendation (BUY/HOLD/SELL)
2. Confidence level (as percentage)
3. Key reasoning
4. Risk assessment
5. Specific action steps

Keep your response conversational and engaging like a trusted mentor, using emojis appropriately. Be confident but also risk-aware."""
                
                response = client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=800,
                    temperature=0.7,
                    messages=[{
                        "role": "user",
                        "content": financial_prompt
                    }]
                )
                
                processing_time = int((time.time() - start_time) * 1000)
                
                if response and response.content:
                    recommendation = response.content[0].text
                    
                    print(f"✅ Success ({processing_time}ms)")
                    print(f"🧠 Components: Claude Financial Analysis")
                    
                    # Show first 300 chars of recommendation
                    if len(recommendation) > 300:
                        preview = recommendation[:300] + "..."
                    else:
                        preview = recommendation
                    
                    print(f"📈 Recommendation: {preview}")
                else:
                    print(f"❌ No response from Claude")
                    
            except Exception as e:
                print(f"❌ Exception: {e}")
            
            # Wait between requests
            if i < len(test_queries):
                print("⏳ Waiting 2 seconds...")
                await asyncio.sleep(2)
        
        print(f"\n🎉 Claude-Only SuperNova testing complete!")
        print("💡 Claude can provide financial analysis independently!")
        
    except ImportError:
        print("❌ Anthropic package not installed. Run: pip install anthropic")
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_claude_supernova())
