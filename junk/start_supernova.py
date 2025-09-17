"""
SuperNova AI Enhanced System Launcher
Easy-to-use startup script for the enhanced NovaSignal system
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def print_banner():
    """Print startup banner"""
    print("=" * 60)
    print("SUPERNOVA AI ENHANCED SYSTEM")
    print("Bloomberg Terminal Killer")
    print("=" * 60)

def check_environment():
    """Check if environment is properly configured"""
    print("Checking environment...")

    env_file = Path(".env")
    if not env_file.exists():
        print("ERROR: .env file not found!")
        print("Copy .env.example to .env and add your API keys")
        return False

    # Load environment variables from .env file
    with open(env_file, 'r') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                if value and value != 'your-claude-api-key-here':
                    os.environ[key] = value

    claude_key = os.getenv('CLAUDE_API_KEY')
    if not claude_key or claude_key == 'your-claude-api-key-here':
        print("⚠️  CLAUDE_API_KEY not set - Enhanced AI features will be limited")
        print("💡 Get your API key from: https://console.anthropic.com/")
        choice = input("Continue anyway? (y/n): ").lower()
        if choice != 'y':
            return False
    else:
        print("✅ Claude API key configured")

    return True

def start_enhanced_api():
    """Start the enhanced API server"""
    print("\n🚀 Starting SuperNova Enhanced API...")

    try:
        # Start the API server
        process = subprocess.Popen([
            sys.executable,
            "deploy_enhanced_ai.py",
            "--mode", "api",
            "--port", "8001"
        ])

        print("✅ Enhanced API server starting on http://localhost:8001")
        print("📊 API Documentation: http://localhost:8001/docs")
        return process

    except Exception as e:
        print(f"❌ Failed to start Enhanced API: {e}")
        return None

def start_existing_novaisignal():
    """Start your existing NovaSignal desktop app"""
    print("\n🖥️  Starting existing NovaSignal WPF app...")

    # Check if WPF app exists
    wpf_paths = [
        "NovaSignal.exe",
        "bin/Debug/NovaSignal.exe",
        "bin/Release/NovaSignal.exe",
        "WPF/bin/Debug/NovaSignal.exe",
        "WPF/bin/Release/NovaSignal.exe"
    ]

    for wpf_path in wpf_paths:
        if Path(wpf_path).exists():
            print(f"✅ Found WPF app at: {wpf_path}")
            try:
                subprocess.Popen([wpf_path])
                print("✅ NovaSignal WPF app started")
                return True
            except Exception as e:
                print(f"❌ Failed to start WPF app: {e}")
                return False

    print("⚠️  NovaSignal WPF app not found in common locations")
    print("💡 You can start it manually and it will connect to the enhanced API")
    return True

def show_integration_info():
    """Show how the enhanced system integrates with existing app"""
    print("\n" + "=" * 60)
    print("🔗 INTEGRATION OVERVIEW")
    print("=" * 60)
    print()
    print("Your existing NovaSignal WPF app now has access to:")
    print("✅ Multi-agent AI analysis (5 specialized agents)")
    print("✅ RAG-powered financial research")
    print("✅ Real-time market data streaming")
    print("✅ Vector-based document search")
    print()
    print("API Endpoints available:")
    print("• POST /ai/analyze/enhanced - Advanced multi-agent analysis")
    print("• POST /ai/analyze/basic - Your existing analysis (preserved)")
    print("• POST /rag/upload_document - Add financial documents")
    print("• GET /streaming/data/{symbol} - Real-time market data")
    print("• GET /market/overview - Market overview dashboard")
    print()
    print("WPF App Integration:")
    print("• Your existing app continues to work normally")
    print("• Enhanced features available via API calls")
    print("• Backward compatibility maintained")
    print()

def show_usage_examples():
    """Show usage examples"""
    print("📚 USAGE EXAMPLES")
    print("=" * 60)
    print()
    print("1. Enhanced AI Analysis:")
    print("   curl -X POST http://localhost:8001/ai/analyze/enhanced \\")
    print('     -H "Content-Type: application/json" \\')
    print('     -d \'{"query": "Should I buy AAPL?", "symbol": "AAPL"}\'')
    print()
    print("2. Upload Financial Document:")
    print("   curl -X POST http://localhost:8001/rag/upload_document \\")
    print('     -H "Content-Type: application/json" \\')
    print('     -d \'{"document_text": "Q4 earnings report...", "document_type": "earnings"}\'')
    print()
    print("3. Real-time Market Data:")
    print("   curl http://localhost:8001/streaming/data/AAPL")
    print()

def main():
    """Main launcher function"""
    print_banner()

    # Check environment
    if not check_environment():
        print("\n❌ Environment check failed. Please fix the issues above.")
        input("Press Enter to exit...")
        return

    print("✅ Environment check passed")

    # Start enhanced API
    api_process = start_enhanced_api()
    if not api_process:
        print("\n❌ Failed to start Enhanced API")
        input("Press Enter to exit...")
        return

    # Wait for API to start
    print("⏳ Waiting for API to initialize...")
    time.sleep(5)

    # Start existing NovaSignal app
    start_existing_novaisignal()

    # Show integration info
    show_integration_info()
    show_usage_examples()

    print("\n🎉 SuperNova AI Enhanced System is now running!")
    print("\nWhat's running:")
    print("✅ Enhanced API Server: http://localhost:8001")
    print("✅ Your existing WPF app (if found)")
    print("✅ Multi-agent AI analysis")
    print("✅ RAG document system")
    print()
    print("💡 Next Steps:")
    print("1. Open your WPF app and test the enhanced features")
    print("2. Visit http://localhost:8001/docs for API documentation")
    print("3. Try the enhanced analysis endpoints")
    print()
    print("Press Ctrl+C to stop all services")

    try:
        # Keep running until user stops
        api_process.wait()
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping SuperNova AI Enhanced System...")
        if api_process:
            api_process.terminate()
        print("✅ All services stopped")

if __name__ == "__main__":
    main()