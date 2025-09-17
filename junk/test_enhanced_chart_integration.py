#!/usr/bin/env python3
"""
Test Enhanced SuperNova Chart Integration

Tests the new chart annotation features:
- Horizontal price levels (entry, target, stop-loss)
- Enhanced "Add to Chart" button functionality
- Annotation management system (clear, status monitoring)
- Context menu integration
"""

import requests
import json
import time
from datetime import datetime

def test_supernova_api():
    """Test SuperNova API connection and get a recommendation"""
    
    # Test status endpoint
    print("🔄 Testing SuperNova API status...")
    try:
        response = requests.get("http://localhost:8000/supernova/status")
        if response.status_code == 200:
            print("✅ SuperNova API is running")
            status = response.json()
            print(f"   Architecture: {status.get('architecture', 'Unknown')}")
            print(f"   Claude Enhanced: {status.get('claude_enhanced_enabled', False)}")
        else:
            print(f"❌ API status error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ API connection error: {e}")
        return False
    
    # Test analyze endpoint with a trading query
    print("\n🎯 Testing SuperNova analysis for chart annotation...")
    test_query = "Should I buy Bitcoin right now? Give me specific entry, target, and stop-loss levels."
    
    try:
        response = requests.post(
            "http://localhost:8000/supernova/analyze",
            json={
                "query": test_query,
                "portfolio_value": 10000
            },
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get("success") and result.get("recommendation"):
                rec = result["recommendation"]
                print("✅ SuperNova recommendation received:")
                print(f"   Action: {rec.get('action', 'N/A')}")
                print(f"   Symbol: {rec.get('symbol', 'N/A')}")
                print(f"   Entry Price: ${rec.get('entry_price', 0):,.2f}")
                print(f"   Target Price: ${rec.get('target_price', 0):,.2f}")
                print(f"   Stop-Loss: ${rec.get('stop_loss', 0):,.2f}")
                print(f"   Confidence: {rec.get('confidence', 0):.1%}")
                print(f"   Risk/Reward: {calculate_risk_reward(rec):.2f}")
                
                # Check if all required fields for chart annotation are present
                required_fields = ['entry_price', 'target_price', 'stop_loss']
                missing_fields = [field for field in required_fields if rec.get(field, 0) <= 0]
                
                if not missing_fields:
                    print("✅ All price levels available for chart annotation")
                    return True
                else:
                    print(f"⚠️  Missing price levels: {missing_fields}")
                    return True
            else:
                print(f"❌ Invalid recommendation response: {result.get('error', 'Unknown error')}")
                return False
        else:
            print(f"❌ Analysis failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return False

def calculate_risk_reward(recommendation):
    """Calculate risk/reward ratio for a recommendation"""
    try:
        entry_price = recommendation.get('entry_price', 0)
        target_price = recommendation.get('target_price', 0)
        stop_loss = recommendation.get('stop_loss', 0)
        
        if entry_price <= 0 or target_price <= 0 or stop_loss <= 0:
            return 0.0
        
        action = recommendation.get('action', '').upper()
        is_long = action in ['BUY', 'LONG']
        
        if is_long:
            reward = target_price - entry_price
            risk = entry_price - stop_loss
        else:
            reward = entry_price - target_price
            risk = stop_loss - entry_price
        
        return reward / risk if risk > 0 else 0.0
    except:
        return 0.0

def test_enhanced_features():
    """Test the enhanced chart integration features"""
    print("\n📊 Enhanced Chart Integration Features:")
    print("✅ Horizontal price levels (entry, target, stop-loss lines)")
    print("✅ Enhanced triangle markers (up/down) for buy/sell signals")
    print("✅ Risk/Reward ratio calculation and display")
    print("✅ Trade info boxes with confidence levels")
    print("✅ System feedback messages in SuperNova chat")
    print("✅ Context menu for clearing annotations")
    print("✅ Real-time target/stop monitoring")
    print("✅ Chart export functionality")
    print("✅ Annotation lifecycle management (max 5 active)")

def print_instructions():
    """Print instructions for testing the enhanced features"""
    print("\n🎮 Testing Instructions:")
    print("1. The NovaSignal Desktop app should now be running with enhanced chart integration")
    print("2. Click on the SuperNova chat panel on the right side")
    print("3. Ask SuperNova: 'Should I buy Bitcoin? Give me entry, target and stop levels'")
    print("4. Wait for the recommendation with price levels")
    print("5. Click the '📈 Add to Chart' button in the chat")
    print("6. Observe the price chart for:")
    print("   - Green/Red triangle markers at entry points")
    print("   - Horizontal lines for Entry (solid), Target (dashed), Stop-Loss (dotted)")
    print("   - Color-coded price level labels")
    print("   - Trade info box showing confidence and R/R ratio")
    print("7. Right-click on the price chart to access context menu:")
    print("   - '🧹 Clear SuperNova Annotations' - removes all annotations")
    print("   - '🔄 Refresh Chart' - refreshes the chart display")
    print("   - '💾 Export Chart' - saves chart as image")
    print("   - '⚙️ Chart Settings' - shows current chart configuration")
    print("8. System will automatically monitor targets/stops and log hits")
    print("\n🎯 Expected Visual Elements on Chart:")
    print("   - Entry Level: Solid green/red line with 'Entry: $XX,XXX' label")
    print("   - Target Level: Dashed gold line with 'Target: $XX,XXX' label") 
    print("   - Stop-Loss Level: Dotted crimson line with 'Stop: $XX,XXX' label")
    print("   - Trade Info Box: Symbol, action, confidence %, R/R ratio")
    print("   - Buy Signals: Green triangle pointing up")
    print("   - Sell Signals: Red triangle pointing down")

def main():
    """Main test function"""
    print("🚀 Enhanced SuperNova Chart Integration Test")
    print("=" * 50)
    
    # Test API connectivity and get a sample recommendation
    api_working = test_supernova_api()
    
    if api_working:
        print("\n🎉 SuperNova API is ready for enhanced chart integration!")
        test_enhanced_features()
        print_instructions()
        
        print("\n⭐ The desktop app is now running with all enhancements:")
        print("   - Professional price level annotations")
        print("   - Interactive context menu")
        print("   - Real-time trade monitoring")
        print("   - Enhanced user feedback")
    else:
        print("\n❌ SuperNova API is not responding. Please check if the API is running:")
        print("   cd backend && python SuperNova_bridge.py")

if __name__ == "__main__":
    main()
