# RunPod Docker Image Fix 🐳

## ❌ **Error:**
```
Error response from daemon: manifest for runpod/pytorch:2.1 not found: manifest unknown
```

## ✅ **Solution: Use Correct Docker Images**

The image `runpod/pytorch:2.1` doesn't exist. Here are the **correct working images**:

### **🥇 Recommended (Latest PyTorch with CUDA 11.8):**
```
runpod/pytorch:2.1.0-py3.10-cuda11.8.0-devel-ubuntu22.04
```

### **🥈 Alternative Options:**
```
# Older but stable PyTorch
runpod/pytorch:1.13.1-py3.10-cuda11.8.0-devel-ubuntu22.04

# Official PyTorch (if RunPod images fail)
pytorch/pytorch:2.1.0-cuda11.8-cudnn8-devel

# Latest CUDA 12 (if available)
runpod/pytorch:2.1.0-py3.10-cuda12.1.1-devel-ubuntu22.04
```

---

## 🛠️ **How to Fix in RunPod:**

### **Method 1: Use RunPod Template (Easiest)**
1. **Don't use "Custom Image"** 
2. **Select "Templates"** tab in RunPod
3. **Choose "PyTorch"** template
4. **Select latest version** (usually PyTorch 2.x)
5. **Continue with your other settings**

### **Method 2: Custom Container Image**
If you need to specify the image manually:

1. **Container Image:** `runpod/pytorch:2.1.0-py3.10-cuda11.8.0-devel-ubuntu22.04`
2. **Or try:** `pytorch/pytorch:2.1.0-cuda11.8-cudnn8-devel`

---

## 🔍 **How to Find Valid Images:**

### **Check RunPod's Available Images:**
1. Go to RunPod templates
2. Look at PyTorch templates
3. Note the exact image names they use

### **Verify Image Exists:**
You can check if a Docker image exists at:
- Docker Hub: https://hub.docker.com/r/runpod/pytorch/tags
- Or: https://hub.docker.com/r/pytorch/pytorch/tags

---

## ⚡ **Quick Deploy Commands:**

Once your pod is running with the correct image:

```bash
# Connect to your pod and run:
cd /workspace

# Upload your runpod_deploy.sh file, then:
chmod +x runpod_deploy.sh
./runpod_deploy.sh
```

---

## 🎯 **Complete Working Configuration:**

```yaml
# RunPod Pod Settings
Template: PyTorch (from templates, not custom)
GPU: RTX 4090 (24GB VRAM)
Container Disk: 30 GB
Volume Disk: 100 GB
Volume Mount Path: /workspace

# Environment Variables:
HF_HOME=/workspace/.huggingface
TRANSFORMERS_CACHE=/workspace/.cache/transformers
TORCH_HOME=/workspace/.cache/torch
PIP_CACHE_DIR=/workspace/.pip_cache
PYTHONPATH=/workspace:/workspace/FinGPT
FINGPT_API_KEY=your-secure-key

# Exposed Ports:
HTTP: 8003, 8888
TCP: 22 (SSH)
```

---

## 🚨 **If Problems Persist:**

### **Try Official PyTorch Image:**
```
pytorch/pytorch:2.1.0-cuda11.8-cudnn8-devel
```

### **Or Use RunPod's Base Images:**
```
runpod/base:0.4.0-cuda11.8.0
```
(Then manually install PyTorch)

### **Check RunPod Status:**
- RunPod's Docker registry might be temporarily down
- Try again in a few minutes
- Check RunPod Discord/status page

---

## ✅ **What Should Work:**

1. **Select "PyTorch" from Templates** (recommended)
2. **Or use:** `runpod/pytorch:2.1.0-py3.10-cuda11.8.0-devel-ubuntu22.04`
3. **Configure your volume disk** to `/workspace`
4. **Add environment variables**
5. **Launch pod**

This should resolve the Docker manifest error! 🚀
