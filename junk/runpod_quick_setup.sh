#!/bin/bash

# RunPod FinGPT Server Quick Setup
# ================================
# 
# One-command setup for new RunPod instances
# Usage: curl -s https://raw.githubusercontent.com/kaydenraquel-crypto/fingpt/main/runpod_quick_setup.sh | bash

set -e

echo "🚀 RunPod FinGPT Server Quick Setup"
echo "==================================="

# Configuration
FINGPT_API_KEY=${FINGPT_API_KEY:-"runpod-fingpt-2024"}
WORKSPACE_DIR="/workspace"
SERVER_DIR="$WORKSPACE_DIR/fingpt_server"
GITHUB_REPO="https://raw.githubusercontent.com/kaydenraquel-crypto/fingpt/main"

echo "📡 Downloading from GitHub repo..."

# 1. Verify we're on volume disk
echo "🔍 Step 1: Volume Disk Verification"
if mountpoint -q /workspace; then
    echo "✅ /workspace is properly mounted as volume disk"
    df -h /workspace
else
    echo "❌ WARNING: /workspace may not be mounted as volume disk!"
    echo "   Please check your RunPod volume disk setup."
fi

# 2. Create directories
echo "📁 Step 2: Creating Directories"
mkdir -p $SERVER_DIR
mkdir -p $WORKSPACE_DIR/.cache
mkdir -p $WORKSPACE_DIR/.pip_cache
mkdir -p $WORKSPACE_DIR/.huggingface
mkdir -p $WORKSPACE_DIR/models

# 3. Set environment variables for this session
echo "🔧 Step 3: Setting Environment Variables"
export HF_HOME="$WORKSPACE_DIR/.huggingface"
export TRANSFORMERS_CACHE="$WORKSPACE_DIR/.cache/transformers"
export HF_DATASETS_CACHE="$WORKSPACE_DIR/.cache/datasets"
export TORCH_HOME="$WORKSPACE_DIR/.cache/torch"
export PIP_CACHE_DIR="$WORKSPACE_DIR/.pip_cache"
export PYTHONPATH="$WORKSPACE_DIR"
export FINGPT_API_KEY="$FINGPT_API_KEY"

echo "Environment variables set:"
echo "   HF_HOME: $HF_HOME"
echo "   PIP_CACHE_DIR: $PIP_CACHE_DIR"
echo "   FINGPT_API_KEY: $FINGPT_API_KEY"

# 4. System packages
echo "📦 Step 4: Installing System Packages"
apt update -qq
apt install -y -qq git wget curl vim htop screen tmux

# 5. Download server files from GitHub
echo "⬇️  Step 5: Downloading Server Files from GitHub"
cd $SERVER_DIR

# Download main server file
wget -q "$GITHUB_REPO/runpod_fingpt_server.py" -O runpod_fingpt_server.py
echo "✅ Downloaded runpod_fingpt_server.py"

# Download environment file template
wget -q "$GITHUB_REPO/.env.template" -O .env 2>/dev/null || cat > .env << 'EOF'
# API Configuration
FINGPT_API_KEY=runpod-fingpt-2024
IDLE_SHUTDOWN_MINUTES=30
MAX_BATCH_SIZE=4
ENABLE_AUTO_SHUTDOWN=true
CUDA_VISIBLE_DEVICES=0

# Python and Cache Paths (Volume Disk)
PYTHONPATH=/workspace
HF_HOME=/workspace/.huggingface
TRANSFORMERS_CACHE=/workspace/.cache/transformers
HF_DATASETS_CACHE=/workspace/.cache/datasets
TORCH_HOME=/workspace/.cache/torch
PIP_CACHE_DIR=/workspace/.pip_cache

# Model and Data Paths (Volume Disk)
MODELS_DIR=/workspace/models
DATA_DIR=/workspace/data
EOF

echo "✅ Created .env file"

# 6. Install Python packages
echo "🐍 Step 6: Installing Python Packages (cached to volume disk)"

# Upgrade pip
pip install --upgrade pip --cache-dir="$PIP_CACHE_DIR" -q

echo "Installing PyTorch..."
pip install --cache-dir="$PIP_CACHE_DIR" -q torch torchvision torchaudio

echo "Installing FastAPI and server dependencies..."
pip install --cache-dir="$PIP_CACHE_DIR" -q \
    fastapi \
    uvicorn \
    httpx \
    python-multipart \
    psutil \
    pydantic

echo "Installing ML and FinGPT dependencies..."
pip install --cache-dir="$PIP_CACHE_DIR" -q \
    transformers \
    accelerate \
    datasets \
    pandas \
    numpy \
    scipy \
    scikit-learn \
    anthropic

# 7. Create startup scripts
echo "📜 Step 7: Creating Startup Scripts"

# Main startup script
cat > $SERVER_DIR/start_server.sh << 'EOF'
#!/bin/bash
cd /workspace/fingpt_server

echo "🚀 Starting FinGPT Server..."
echo "API Key: ${FINGPT_API_KEY:0:8}..."

# Load environment variables
source .env 2>/dev/null || true

# Set environment variables
export HF_HOME="/workspace/.huggingface"
export TRANSFORMERS_CACHE="/workspace/.cache/transformers"
export PIP_CACHE_DIR="/workspace/.pip_cache"
export PYTHONPATH="/workspace"

echo "GPU: $(nvidia-smi --query-gpu=name --format=csv,noheader,nounits 2>/dev/null || echo 'Not detected')"
echo "GPU Memory: $(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits 2>/dev/null || echo 'Not detected') MB"

# Start server
python runpod_fingpt_server.py
EOF

# Background startup script
cat > $SERVER_DIR/start_background.sh << 'EOF'
#!/bin/bash
cd /workspace/fingpt_server

# Kill any existing server
pkill -f "runpod_fingpt_server.py" || true
sleep 2

# Start in screen session
screen -dmS fingpt-server ./start_server.sh

echo "🚀 FinGPT Server started in background"
echo "📊 View logs: screen -r fingpt-server"
echo "🛑 Stop server: screen -S fingpt-server -X quit"
echo "🏥 Health check: curl http://localhost:8003/health"

# Wait a moment and check if it started
sleep 3
if screen -list | grep -q "fingpt-server"; then
    echo "✅ Server is running in screen session"
else
    echo "❌ Server may have failed to start"
    echo "Check logs with: screen -r fingpt-server"
fi
EOF

# Quick restart script
cat > $SERVER_DIR/restart_server.sh << 'EOF'
#!/bin/bash
echo "🔄 Restarting FinGPT Server..."

# Stop existing server
screen -S fingpt-server -X quit 2>/dev/null || true
pkill -f "runpod_fingpt_server.py" || true

# Wait a moment
sleep 2

# Start again
cd /workspace/fingpt_server
./start_background.sh
EOF

# Make scripts executable
chmod +x $SERVER_DIR/start_server.sh
chmod +x $SERVER_DIR/start_background.sh
chmod +x $SERVER_DIR/restart_server.sh

# 8. Create global shortcuts
echo "🔗 Step 8: Creating Global Command Shortcuts"
ln -sf $SERVER_DIR/start_server.sh /usr/local/bin/start-fingpt
ln -sf $SERVER_DIR/start_background.sh /usr/local/bin/start-fingpt-bg
ln -sf $SERVER_DIR/restart_server.sh /usr/local/bin/restart-fingpt

# 9. Test GPU availability
echo "🎮 Step 9: GPU Verification"
if command -v nvidia-smi &> /dev/null; then
    echo "GPU Information:"
    nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
    
    # Test PyTorch GPU
    python -c "
import torch
print(f'PyTorch version: {torch.__version__}')
print(f'CUDA available: {torch.cuda.is_available()}')
if torch.cuda.is_available():
    print(f'GPU count: {torch.cuda.device_count()}')
    print(f'GPU name: {torch.cuda.get_device_name(0)}')
    print(f'GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB')
" 2>/dev/null || echo "PyTorch GPU test failed (this is normal during setup)"
else
    echo "⚠️ nvidia-smi not found - GPU may not be available"
fi

# 10. Final verification and status
echo ""
echo "✅ RunPod FinGPT Setup Complete!"
echo "==============================="
echo ""
echo "📋 Quick Commands:"
echo "   start-fingpt       - Start server (foreground)"
echo "   start-fingpt-bg    - Start server (background)"
echo "   restart-fingpt     - Restart server"
echo ""
echo "📊 Files Created:"
echo "   Server: $SERVER_DIR/runpod_fingpt_server.py"
echo "   Config: $SERVER_DIR/.env"
echo "   Scripts: $SERVER_DIR/*.sh"
echo ""
echo "🚀 To start the server now:"
echo "   cd /workspace/fingpt_server"
echo "   ./start_server.sh"
echo ""
echo "🌐 Or start in background:"
echo "   start-fingpt-bg"
echo ""
echo "🎯 Your server will be available at:"
echo "   https://YOUR-POD-ID-8003.proxy.runpod.net"
echo ""

# Save deployment info
cat > $SERVER_DIR/deployment_info.txt << EOF
RunPod FinGPT Server Deployment
===============================
Deployed: $(date)
Server Directory: $SERVER_DIR
API Key: $FINGPT_API_KEY

Quick Commands:
- start-fingpt-bg    # Start in background
- restart-fingpt     # Restart server
- screen -r fingpt-server  # View logs

Endpoints:
- Health: https://YOUR-POD-ID-8003.proxy.runpod.net/health
- API: https://YOUR-POD-ID-8003.proxy.runpod.net/analyze
- Docs: https://YOUR-POD-ID-8003.proxy.runpod.net/docs

Environment:
$(env | grep -E "(HF_HOME|TRANSFORMERS_CACHE|PIP_CACHE_DIR|FINGPT_API_KEY)")
EOF

echo "📄 Deployment info saved to: $SERVER_DIR/deployment_info.txt"
echo ""
echo "🎉 Setup complete! Ready to start your FinGPT server!"
