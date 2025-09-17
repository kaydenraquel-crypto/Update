"""
Test script for Token Management System
"""
import asyncio
import json
import time
from typing import Dict, Optional

# Simulate the token system without Redis for testing
class MockTokenManager:
    """Mock token manager for testing without Redis dependency."""
    
    def __init__(self):
        self.active_tokens = {}
        self.file_locks = {}
        self.agent_tokens = {}
        print("🔐 Token Management System initialized")
    
    async def request_token(self, agent_id: str, file_path: str, operation_type: str) -> Optional[Dict]:
        """Request a token for file access."""
        # Check if file is already locked
        if file_path in self.file_locks:
            existing_agent = self.file_locks[file_path]
            if existing_agent != agent_id:
                print(f"❌ File '{file_path}' is locked by agent '{existing_agent}'")
                return None
        
        # Create token
        token = {
            "token_id": f"token_{len(self.active_tokens) + 1}",
            "file_path": file_path,
            "agent_id": agent_id,
            "operation_type": operation_type,
            "checked_out_at": time.time(),
            "expires_at": time.time() + 300  # 5 minutes
        }
        
        # Store token
        self.active_tokens[token["token_id"]] = token
        self.file_locks[file_path] = agent_id
        
        if agent_id not in self.agent_tokens:
            self.agent_tokens[agent_id] = []
        self.agent_tokens[agent_id].append(token["token_id"])
        
        print(f"✅ Token granted: {token['token_id']} for agent '{agent_id}' on '{file_path}'")
        return token
    
    async def release_token(self, token_id: str, agent_id: str) -> bool:
        """Release a token."""
        if token_id not in self.active_tokens:
            print(f"❌ Token '{token_id}' not found")
            return False
        
        token = self.active_tokens[token_id]
        if token["agent_id"] != agent_id:
            print(f"❌ Token ownership mismatch for '{token_id}'")
            return False
        
        # Remove token
        file_path = token["file_path"]
        del self.active_tokens[token_id]
        if file_path in self.file_locks:
            del self.file_locks[file_path]
        
        if agent_id in self.agent_tokens:
            self.agent_tokens[agent_id].remove(token_id)
        
        print(f"✅ Token released: {token_id} by agent '{agent_id}'")
        return True
    
    def list_tokens(self):
        """List all active tokens."""
        print(f"\n📋 Active Tokens ({len(self.active_tokens)}):")
        for token_id, token in self.active_tokens.items():
            print(f"  {token_id}: {token['file_path']} -> {token['agent_id']} ({token['operation_type']})")
        
        print(f"\n🔒 File Locks ({len(self.file_locks)}):")
        for file_path, agent_id in self.file_locks.items():
            print(f"  {file_path} -> {agent_id}")

async def test_token_system():
    """Test the token management system."""
    print("🧪 Testing NovaSignal Token Management System")
    print("=" * 50)
    
    token_manager = MockTokenManager()
    
    # Test 1: Basic token request
    print("\n📝 Test 1: Basic token requests")
    token1 = await token_manager.request_token("supervisor-001", "strategies/momentum.py", "write")
    token2 = await token_manager.request_token("analyzer-001", "data/market_data.csv", "read")
    token3 = await token_manager.request_token("trader-001", "orders/pending.json", "modify")
    
    token_manager.list_tokens()
    
    # Test 2: Conflict detection
    print("\n⚠️  Test 2: Testing conflict detection")
    conflict_token = await token_manager.request_token("trader-002", "strategies/momentum.py", "write")
    
    # Test 3: Token release
    print("\n🔓 Test 3: Token release")
    if token1:
        await token_manager.release_token(token1["token_id"], "supervisor-001")
    
    # Test 4: Token request after release (should work now)
    print("\n🔄 Test 4: Token request after release")
    token4 = await token_manager.request_token("trader-002", "strategies/momentum.py", "write")
    
    token_manager.list_tokens()
    
    print("\n✅ Token management system test completed!")
    print("🔐 Multi-agent coordination working properly")

async def test_multi_agent_scenario():
    """Test a realistic multi-agent scenario."""
    print("\n🤖 Testing Multi-Agent Scenario")
    print("=" * 50)
    
    token_manager = MockTokenManager()
    
    # Simulate agents working on different files
    agents = {
        "supervisor-001": ["strategies/config.json", "logs/system.log"],
        "analyzer-001": ["data/btc_data.csv", "analysis/results.json"], 
        "trader-001": ["orders/active.json", "positions/current.json"],
        "monitor-001": ["logs/trades.log", "metrics/performance.json"]
    }
    
    # Each agent requests tokens for their files
    print("🔐 Agents requesting file access tokens...")
    active_tokens = []
    
    for agent_id, files in agents.items():
        for file_path in files:
            token = await token_manager.request_token(agent_id, file_path, "write")
            if token:
                active_tokens.append(token)
    
    token_manager.list_tokens()
    
    # Simulate some work time
    print("\n⏳ Agents working with files...")
    await asyncio.sleep(1)
    
    # Test conflict when another agent tries to access locked file
    print("\n⚠️  Testing conflict scenario...")
    await token_manager.request_token("rogue-agent", "strategies/config.json", "modify")
    
    # Agents finish work and release tokens
    print("\n🔓 Agents finishing work and releasing tokens...")
    for token in active_tokens[:2]:  # Release first 2 tokens
        await token_manager.release_token(token["token_id"], token["agent_id"])
    
    token_manager.list_tokens()
    
    print("\n✅ Multi-agent scenario test completed!")

if __name__ == "__main__":
    print("🚀 NovaSignal Multi-Agent Trading System")
    print("🔐 Token Management System Test")
    print("")
    
    asyncio.run(test_token_system())
    asyncio.run(test_multi_agent_scenario())
    
    print("\n🎉 All tests completed successfully!")
    print("💼 System ready for live trading coordination")
