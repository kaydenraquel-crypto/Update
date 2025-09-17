# RunPod Setup Guide for FinGPT Server 🚀

## 🎯 Recommended Specifications

### **Minimum Requirements:**
- **GPU:** RTX 4090 (24GB VRAM) or A5000 (24GB VRAM)
- **RAM:** 32GB system RAM
- **Storage:** 50GB+ SSD
- **CPU:** 8+ cores

### **Optimal Performance:**
- **GPU:** RTX A6000 (48GB VRAM) or H100 (80GB VRAM)
- **RAM:** 64GB system RAM  
- **Storage:** 100GB+ NVMe SSD
- **CPU:** 16+ cores

### **Budget Option:**
- **GPU:** RTX 3090 (24GB VRAM)
- **RAM:** 24GB system RAM
- **Storage:** 30GB+ SSD
- **CPU:** 6+ cores

## 💰 Cost Analysis (Approximate RunPod Pricing)

| GPU Type | VRAM | $/hour | Performance | Recommendation |
|----------|------|--------|-------------|----------------|
| RTX 4090 | 24GB | $0.50-0.70 | Excellent | ⭐⭐⭐⭐⭐ Best Value |
| RTX A6000 | 48GB | $1.20-1.60 | Superior | ⭐⭐⭐⭐ Overkill but future-proof |
| RTX 3090 | 24GB | $0.40-0.60 | Good | ⭐⭐⭐ Budget choice |
| H100 | 80GB | $3.00-4.50 | Extreme | ⭐⭐ Expensive for FinGPT |

**🎯 Recommended: RTX 4090 (24GB) - Perfect balance of performance and cost**

## 🛠️ RunPod Setup Steps

### 1. Create RunPod Account
- Visit: https://www.runpod.io/
- Sign up and add payment method
- Get $10 free credits for testing

### 2. Launch GPU Pod
**Template Selection:**
```
Template: PyTorch (Latest)
GPU: RTX 4090 (24GB VRAM)
Container Disk: 30GB
Volume Disk: 100GB (for persistent storage)
```

### 3. Pod Configuration
```bash
# When creating pod, use these settings:
GPU Count: 1x RTX 4090
Container Image: runpod/pytorch:2.1.0-py3.10-cuda11.8.0-devel-ubuntu22.04
# Alternative images that work:
# runpod/pytorch:1.13.1-py3.10-cuda11.8.0-devel-ubuntu22.04
# pytorch/pytorch:2.1.0-cuda11.8-cudnn8-devel
Exposed HTTP Ports: 8003, 8888 (for Jupyter)
Environment Variables:
  - PYTHONPATH=/workspace
  - CUDA_VISIBLE_DEVICES=0
```

## 🔧 Post-Launch Setup Commands

### 1. Connect to Your Pod
```bash
# Via SSH (get connection details from RunPod dashboard)
ssh root@your-pod-ip -p your-pod-port

# Or use the web terminal in RunPod interface
```

### 2. System Preparation
```bash
# Update system and install dependencies
apt update && apt upgrade -y
apt install -y git wget curl vim htop nvtop

# Install Python dependencies
pip install --upgrade pip
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

### 3. Install FinGPT Dependencies
```bash
# Clone FinGPT repository
cd /workspace
git clone https://github.com/AI4Finance-Foundation/FinGPT.git
cd FinGPT

# Install specific requirements for your setup
pip install -r requirements.txt
pip install fastapi uvicorn httpx python-multipart
```

### 4. Verify GPU Setup
```bash
# Check GPU availability
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU count: {torch.cuda.device_count()}'); print(f'GPU name: {torch.cuda.get_device_name(0)}')"

# Monitor GPU usage
nvtop  # Real-time GPU monitoring
```

## 📁 Deploy Your FinGPT Server

### 1. Upload Your Server Script
```bash
# Create the server directory
mkdir -p /workspace/fingpt_server
cd /workspace/fingpt_server

# Upload your fingpt_remote_server.py here
# You can use RunPod's file upload or scp
```

### 2. Create Startup Script
```bash
# Create startup.sh
cat > /workspace/startup.sh << 'EOF'
#!/bin/bash
cd /workspace/fingpt_server
echo "🚀 Starting FinGPT Remote Server..."
echo "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader,nounits)"
python fingpt_remote_server.py
EOF

chmod +x /workspace/startup.sh
```

### 3. Test the Server
```bash
# Start the server
cd /workspace/fingpt_server
python fingpt_remote_server.py

# Test from another terminal
curl http://localhost:8003/health
```

## 🌐 Network Configuration

### 1. Port Forwarding
```bash
# In RunPod dashboard, expose these ports:
HTTP Ports: 8003 (FinGPT API)
            8888 (Jupyter - optional)

# Your public URL will be:
# https://your-pod-id-8003.proxy.runpod.net
```

### 2. Firewall Settings
```bash
# Allow incoming connections
ufw allow 8003
ufw allow 8888
```

## 🔒 Security Best Practices

### 1. API Authentication
```python
# Add to your fingpt_remote_server.py
import os
API_KEY = os.getenv('FINGPT_API_KEY', 'your-secure-key-here')

# Require API key for requests
from fastapi import HTTPException, Depends
from fastapi.security import HTTPBearer

security = HTTPBearer()

def verify_api_key(token: str = Depends(security)):
    if token.credentials != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return token
```

### 2. Environment Variables
```bash
# Set secure environment variables
export FINGPT_API_KEY="your-super-secret-key"
export CUDA_VISIBLE_DEVICES=0
```

## 📊 Performance Monitoring

### 1. GPU Monitoring Script
```bash
# Create monitor.py
cat > /workspace/monitor.py << 'EOF'
import subprocess
import time
import json

def get_gpu_stats():
    result = subprocess.run([
        'nvidia-smi', '--query-gpu=utilization.gpu,memory.used,memory.total,temperature.gpu',
        '--format=csv,noheader,nounits'
    ], capture_output=True, text=True)
    
    stats = result.stdout.strip().split(', ')
    return {
        'gpu_utilization': f"{stats[0]}%",
        'memory_used': f"{stats[1]} MB",
        'memory_total': f"{stats[2]} MB", 
        'temperature': f"{stats[3]}°C"
    }

while True:
    stats = get_gpu_stats()
    print(f"🎮 GPU: {stats['gpu_utilization']} | 💾 Memory: {stats['memory_used']}/{stats['memory_total']} | 🌡️ Temp: {stats['temperature']}")
    time.sleep(5)
EOF
```

### 2. Log Analysis
```bash
# Monitor server logs
tail -f /workspace/fingpt_server/server.log

# Check system resources
htop
```

## 💡 Cost Optimization Tips

### 1. Auto-Shutdown
```bash
# Create auto-shutdown script for idle periods
cat > /workspace/auto_shutdown.py << 'EOF'
import time
import subprocess
import requests
from datetime import datetime, timedelta

IDLE_TIMEOUT = 30 * 60  # 30 minutes
LAST_REQUEST_FILE = "/tmp/last_request"

def check_last_request():
    try:
        with open(LAST_REQUEST_FILE, 'r') as f:
            last_time = float(f.read().strip())
        return time.time() - last_time
    except:
        return 0

while True:
    idle_time = check_last_request()
    if idle_time > IDLE_TIMEOUT:
        print(f"🛑 Shutting down after {idle_time/60:.1f} minutes of inactivity")
        subprocess.run(['shutdown', '-h', 'now'])
        break
    time.sleep(60)  # Check every minute
EOF
```

### 2. Usage Tracking
```bash
# Add request logging to your server
echo "$(date): Request received" >> /tmp/last_request_time
echo "$(date +%s)" > /tmp/last_request
```

## 🚀 Quick Start Commands

Once your pod is running:

```bash
# 1. Quick setup
curl -s https://raw.githubusercontent.com/your-repo/setup.sh | bash

# 2. Start FinGPT server
cd /workspace/fingpt_server && python fingpt_remote_server.py

# 3. Test connection
curl https://your-pod-id-8003.proxy.runpod.net/health

# 4. Monitor performance
python /workspace/monitor.py
```

## 📞 Your Connection Details

After setup, update your environment variables:

```bash
# On your local machine:
export REMOTE_FINGPT_URL="https://your-pod-id-8003.proxy.runpod.net"
export FINGPT_API_KEY="your-secure-key"

# Test the connection
python test_enhanced_supernova.py
```

## 🆘 Troubleshooting

### Common Issues:
1. **GPU Not Detected:** Check CUDA installation
2. **Port Not Accessible:** Verify RunPod port forwarding
3. **Out of Memory:** Reduce batch size or use smaller model
4. **Slow Inference:** Check GPU utilization with `nvtop`

### Debug Commands:
```bash
# Check GPU
nvidia-smi

# Check Python environment  
python -c "import torch; print(torch.__version__, torch.cuda.is_available())"

# Check server logs
journalctl -u fingpt-server -f

# Test network connectivity
curl -v http://localhost:8003/health
```

Ready to deploy? Let me know which GPU option you prefer and I'll help you get it running! 🚀
