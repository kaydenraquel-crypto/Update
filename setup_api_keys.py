#!/usr/bin/env python3
"""
API Key Setup Script for NovaSignal Desktop
===========================================

This script helps you add your API keys permanently.
Your keys will be stored in .env.local which is git-ignored.
"""

import os

def setup_api_keys():
    print("🔑 NovaSignal API Key Setup")
    print("=" * 40)
    print("This will set up your API keys in .env.local")
    print("This file is git-ignored and won't be overwritten by updates.\n")

    # Check if .env.local exists
    env_local_path = ".env.local"

    if os.path.exists(env_local_path):
        print(f"✅ Found existing {env_local_path}")
        response = input("Do you want to update your API keys? (y/n): ")
        if response.lower() != 'y':
            print("Cancelled.")
            return

    print("\n📝 Enter your API keys:")
    print("(Leave blank to skip a provider)")
    print("-" * 40)

    # Get API keys from user
    openai_key = input("OpenAI API Key (sk-...): ").strip()
    anthropic_key = input("Anthropic API Key (sk-ant-...): ").strip()

    # Prepare content
    content = """# Personal API Keys - This file is git-ignored and won't be overwritten
# ==================================================================
#
# This file stores your personal API keys permanently.
# It will never be committed to git or overwritten by updates.
#

"""

    if openai_key:
        content += f"# OpenAI API Key\nOPENAI_API_KEY={openai_key}\n\n"
    else:
        content += "# OpenAI API Key (not configured)\n# OPENAI_API_KEY=your_key_here\n\n"

    if anthropic_key:
        content += f"# Anthropic API Key\nANTHROPIC_API_KEY={anthropic_key}\n"
        content += f"CLAUDE_API_KEY={anthropic_key}\n\n"
    else:
        content += "# Anthropic API Key (not configured)\n# ANTHROPIC_API_KEY=your_key_here\n# CLAUDE_API_KEY=your_key_here\n\n"

    content += """# Note: To get API keys:
# - OpenAI: https://platform.openai.com/api-keys
# - Anthropic: https://console.anthropic.com/
"""

    # Write to file
    try:
        with open(env_local_path, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"\n✅ API keys saved to {env_local_path}")
        print("🔒 This file is git-ignored and secure")

        if openai_key or anthropic_key:
            print("\n🚀 Restart your services to use the new API keys:")
            print("   - Stop and restart the AI bridge service")
            print("   - Your keys will now persist across all updates!")
        else:
            print("\n⚠️  No API keys were configured")
            print("   You can run this script again anytime to add keys")

    except Exception as e:
        print(f"\n❌ Error saving keys: {e}")

if __name__ == "__main__":
    setup_api_keys()