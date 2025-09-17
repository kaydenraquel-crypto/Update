import os
import asyncio
import sys

# Set FinRobot as provider
os.environ['SUPERNOVA_REMOTE_PROVIDER'] = 'finrobot'

# Add FinRobot path
finrobot_path = os.path.join(os.path.dirname(__file__), "FinRobot-master")
if os.path.exists(finrobot_path) and finrobot_path not in sys.path:
    sys.path.insert(0, finrobot_path)

from supernova.SuperNovaEnhanced import SuperNovaEnhanced, ClaudeConfig, RemoteFinGPTConfig

async def test():
    s = SuperNovaEnhanced(ClaudeConfig(), RemoteFinGPTConfig())
    await s.initialize()
    r = await s.analyze_query('Should I buy AAPL?')
    print('Action:', r.get('action'))
    print('Source:', r.get('source'))
    print('Architecture:', r.get('architecture'))

asyncio.run(test())