# RunPod Environment Configuration Guide 🚀
## Ensuring FinGPT Uses Volume Disk (Not Container Disk)

### ⚠️ **CRITICAL: Why This Matters**

**Container Disk (`/tmp`, `/var`, `/root`):**
- ❌ **Temporary storage** - erased when pod stops
- ❌ **Limited space** - typically 30-50GB
- ❌ **Data loss** - models, cache, configs disappear
- ❌ **Expensive** - re-download everything on restart

**Volume Disk (`/workspace`):**
- ✅ **Persistent storage** - survives pod restarts
- ✅ **Your allocated space** - 100GB+ as configured
- ✅ **Data persistence** - models, cache, configs saved
- ✅ **Cost efficient** - download once, use forever

---

## 🎯 **RunPod Pod Configuration**

### **1. Pod Template Override Settings:**

```yaml
Container Image: runpod/pytorch:2.1.0-py3.10-cuda11.8.0-devel-ubuntu22.04
GPU: RTX 4090 (24GB VRAM)
Container Disk: 30 GB          # Minimal - just for OS
Volume Disk: 100 GB            # Main storage - INCREASE THIS!
Volume Mount Path: /workspace  # CRITICAL - Must be /workspace
```

### **2. Environment Variables (Add these in RunPod):**

```bash
# Cache and Model Paths (Volume Disk)
HF_HOME=/workspace/.huggingface
TRANSFORMERS_CACHE=/workspace/.cache/transformers
HF_DATASETS_CACHE=/workspace/.cache/datasets
TORCH_HOME=/workspace/.cache/torch
PIP_CACHE_DIR=/workspace/.pip_cache

# Python Path
PYTHONPATH=/workspace:/workspace/FinGPT

# Server Configuration
FINGPT_API_KEY=your-secure-key-here
IDLE_SHUTDOWN_MINUTES=30
ENABLE_AUTO_SHUTDOWN=true
```

### **3. Exposed Ports:**
```
HTTP Ports: 8003, 8888
TCP Ports: 22 (SSH)
```

---

## 🛠️ **Pre-Launch Checklist**

Before launching your pod, verify:

### ✅ **Volume Disk Settings:**
- [ ] Volume Disk size: **100GB or more**
- [ ] Volume Mount Path: **`/workspace`** (exact spelling)
- [ ] Persistent storage: **Enabled**

### ✅ **Template Settings:**
- [ ] Container Image: PyTorch 2.1 with CUDA
- [ ] GPU: RTX 4090 or better
- [ ] Container Disk: 30-50GB (minimal)

### ✅ **Environment Variables:**
- [ ] All cache paths point to `/workspace/*`
- [ ] PYTHONPATH includes `/workspace`
- [ ] API key configured

---

## 🔍 **Post-Launch Verification Commands**

After your pod starts, run these commands to verify everything is on volume disk:

### **1. Check Volume Mount:**
```bash
# Verify /workspace is mounted as volume disk
mountpoint /workspace
df -h /workspace

# Should show something like:
# /workspace is a mountpoint
# /dev/vdb1       99G  1.2G   93G   2% /workspace
```

### **2. Verify Directory Locations:**
```bash
# Check all critical paths are on volume disk
ls -la /workspace/

# Should see:
# drwxr-xr-x 2 root root 4096 Jan  1 12:00 FinGPT/
# drwxr-xr-x 2 root root 4096 Jan  1 12:00 .cache/
# drwxr-xr-x 2 root root 4096 Jan  1 12:00 .huggingface/
# drwxr-xr-x 2 root root 4096 Jan  1 12:00 fingpt_server/
```

### **3. Test Persistence:**
```bash
# Create a test file
echo "persistence test" > /workspace/test.txt

# Stop and restart pod, then check:
cat /workspace/test.txt
# Should still show "persistence test"
```

---

## 🚨 **Common Issues & Solutions**

### **Issue 1: FinGPT Downloads to Container Disk**
**Problem:** Models downloading to `/root/.cache` or `/tmp`

**Solution:**
```bash
# Force environment variables
export HF_HOME="/workspace/.huggingface"
export TRANSFORMERS_CACHE="/workspace/.cache/transformers"

# Verify with:
echo $HF_HOME
echo $TRANSFORMERS_CACHE
```

### **Issue 2: Pip Cache on Container Disk**
**Problem:** Packages re-downloading on restart

**Solution:**
```bash
# Set pip cache to volume disk
export PIP_CACHE_DIR="/workspace/.pip_cache"
mkdir -p /workspace/.pip_cache

# Install with explicit cache location
pip install --cache-dir="/workspace/.pip_cache" transformers
```

### **Issue 3: Models Still Downloading**
**Problem:** HuggingFace models re-downloading

**Solution:**
```bash
# Check HuggingFace cache location
python -c "from transformers import TRANSFORMERS_CACHE; print(TRANSFORMERS_CACHE)"

# Should show: /workspace/.cache/transformers
# If not, set environment variable and restart
```

### **Issue 4: Volume Disk Not Mounted**
**Problem:** `/workspace` not properly mounted

**Solution:**
1. **Stop the pod**
2. **Check RunPod dashboard** → Volume Disk settings
3. **Verify Volume Mount Path** is `/workspace`
4. **Restart pod**

---

## 📋 **Directory Structure (Volume Disk)**

Your `/workspace` should look like this after setup:

```
/workspace/                          # Volume Disk Root
├── FinGPT/                         # FinGPT Repository
│   ├── fingpt/                     # FinGPT Core
│   ├── requirements.txt            # Dependencies
│   └── ...
├── fingpt_server/                  # Your Server
│   ├── runpod_fingpt_server.py    # Main server
│   ├── .env                       # Environment config
│   └── start_server.sh            # Startup script
├── models/                         # Downloaded Models
│   ├── fingpt/                    # FinGPT models
│   └── ...
├── .cache/                        # ML Framework Cache
│   ├── transformers/              # HuggingFace models
│   ├── datasets/                  # HuggingFace datasets
│   ├── torch/                     # PyTorch models
│   └── ...
├── .huggingface/                  # HuggingFace config
├── .pip_cache/                    # Pip package cache
└── data/                          # Training data (if any)
```

---

## 🎯 **Recommended RunPod Configuration**

### **Community Cloud (Budget Option):**
```yaml
GPU: RTX 4090 (24GB VRAM)
Container Disk: 30 GB
Volume Disk: 100 GB
Cost: ~$0.50-0.70/hour
```

### **Secure Cloud (Production):**
```yaml
GPU: RTX A6000 (48GB VRAM)  
Container Disk: 50 GB
Volume Disk: 200 GB
Cost: ~$1.20-1.60/hour
```

---

## ✅ **Quick Verification Script**

Run this after deployment to verify everything is on volume disk:

```bash
#!/bin/bash
echo "🔍 Volume Disk Verification"
echo "========================="

# Check mount point
if mountpoint -q /workspace; then
    echo "✅ /workspace is properly mounted"
else
    echo "❌ /workspace is NOT mounted - CRITICAL ERROR!"
    exit 1
fi

# Check space
echo "📊 Volume disk space:"
df -h /workspace

# Check directories
echo "📁 Critical directories:"
for dir in FinGPT fingpt_server .cache .huggingface models; do
    if [ -d "/workspace/$dir" ]; then
        echo "✅ /workspace/$dir exists"
    else
        echo "⚠️  /workspace/$dir missing (will be created)"
    fi
done

# Check environment variables
echo "🔧 Environment variables:"
echo "HF_HOME: ${HF_HOME:-'NOT SET'}"
echo "TRANSFORMERS_CACHE: ${TRANSFORMERS_CACHE:-'NOT SET'}"
echo "PIP_CACHE_DIR: ${PIP_CACHE_DIR:-'NOT SET'}"

echo "✅ Verification complete!"
```

---

## 💡 **Pro Tips**

1. **Always use `/workspace/*` paths** for any persistent data
2. **Set environment variables** in both RunPod and your `.env` file
3. **Test persistence** by stopping/starting your pod
4. **Monitor disk usage** with `df -h /workspace`
5. **Use symlinks** if software defaults to container disk paths
6. **Backup important configs** to volume disk

---

## 🆘 **Emergency Recovery**

If you accidentally installed to container disk:

### **1. Move Data to Volume Disk:**
```bash
# Move HuggingFace cache
mv ~/.cache/huggingface /workspace/.huggingface
ln -sf /workspace/.huggingface ~/.cache/huggingface

# Move transformers cache
mv ~/.cache/transformers /workspace/.cache/transformers
ln -sf /workspace/.cache/transformers ~/.cache/transformers

# Move pip cache
mv ~/.cache/pip /workspace/.pip_cache
ln -sf /workspace/.pip_cache ~/.cache/pip
```

### **2. Update Environment:**
```bash
# Add to ~/.bashrc for persistence
echo 'export HF_HOME="/workspace/.huggingface"' >> ~/.bashrc
echo 'export TRANSFORMERS_CACHE="/workspace/.cache/transformers"' >> ~/.bashrc
echo 'export PIP_CACHE_DIR="/workspace/.pip_cache"' >> ~/.bashrc
```

---

This setup ensures that your **FinGPT installation, models, cache, and all data persist across pod restarts**, saving you time and money! 🚀
