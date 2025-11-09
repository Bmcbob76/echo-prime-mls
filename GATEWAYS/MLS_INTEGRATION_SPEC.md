# 🎖️ MLS INTEGRATION SPECIFICATION
**Component:** Unified GPU Harvester  
**Authority Level:** 11.0  
**Target System:** MASTER_LAUNCHER_ULTIMATE

---

## 📍 LAUNCHER DETAILS

### **Primary Executable**
```
Path: P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\UNIFIED_GPU_HARVESTER.bat
Type: Batch Script (Windows)
Shell: cmd.exe
Priority: High
```

### **Display Name**
```
GPU Harvester - 10M EKM Mission
```

### **Category**
```
Category: EKM_HARVESTERS
Sub-category: GPU_ACCELERATED
```

---

## 🔧 TECHNICAL SPECIFICATIONS

### **System Requirements**
```json
{
  "python_version": "3.10+",
  "gpu_required": true,
  "gpu_minimum": "GTX 1650 (4GB VRAM) or better",
  "cuda_version": "11.8 or 12.6",
  "disk_space": "50GB minimum",
  "ram_minimum": "16GB",
  "os": "Windows 10/11"
}
```

### **Dependencies (Auto-installed)**
```
- Python venv (created automatically)
- PyTorch with CUDA support
- sentence-transformers
- faiss-cpu or faiss-gpu
- transformers
- accelerate
- bitsandbytes
- numpy, requests, pathlib
```

### **First-Run Time**
```
Initial setup: 25 minutes (downloads ~4GB)
Subsequent runs: 5 seconds
```

---

## 🚀 LAUNCHER FEATURES

### **Auto-Setup**
- ✅ Checks for virtual environment
- ✅ Creates venv if missing (one-time)
- ✅ Installs all dependencies automatically
- ✅ No manual intervention required

### **GPU Optimization**
- ✅ Clears GPU memory
- ✅ Closes GPU-hogging processes
- ✅ Sets CUDA environment variables
- ✅ Displays GPU status before/after

### **Smart Configuration**
- ✅ Uses venv Python if available
- ✅ Falls back to system Python if needed
- ✅ Auto-detects GPU capabilities
- ✅ Optimizes based on available VRAM

---

## 📊 STATUS MONITORING

### **Process Metrics**
```json
{
  "performance": {
    "target_throughput": "3,500-4,000 EKMs/hour",
    "gpu_utilization": "80-95%",
    "vram_usage": "6-7GB (GTX 1080) + 2-3GB (GTX 1650)",
    "duplicate_skip_rate": "40-50%"
  },
  "mission": {
    "total_target": 10000000,
    "current_progress": "Check M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED/",
    "estimated_completion": "~104 days at max speed"
  }
}
```

### **Health Checks**
```python
# Check if running
Process: python.exe (multiple instances)
Working directory: P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS

# Check GPU usage
nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits
Expected: 80-95% on both GPUs

# Check output
Raw EKMs: P:\ECHO_PRIME\MLS_CLEAN\ekm_output\
Organized: M:\MEMORY_ORCHESTRATION\L9_EKM\ORGANIZED\
Expected: Files being created continuously
```

---

## 🎯 MLS INTEGRATION CODE

### **Button Configuration**
```python
{
    "id": "gpu_harvester_unified",
    "name": "GPU Harvester (10M Mission)",
    "category": "EKM_HARVESTERS",
    "executable": "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS\\UNIFIED_GPU_HARVESTER.bat",
    "working_directory": "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS",
    "icon": "⚡",  # Or custom GPU icon
    "color": "#FF6B35",  # Orange-red for GPU/hot
    "priority": "high",
    "auto_restart": false,  # User should control restarts
    "show_console": true,  # Show console output
    "description": "GPU-accelerated EKM harvester targeting 10M knowledge modules. Auto-setup, dual-GPU optimization, semantic deduplication.",
    "estimated_time": "First run: 25min setup + continuous | Later: instant start",
    "requires": ["nvidia_gpu", "cuda"],
    "ports": [],  # No ports needed
    "logs": "P:\\ECHO_PRIME\\MLS_CLEAN\\ekm_output",
    "status_check": {
        "method": "process_name",
        "target": "python.exe",
        "working_dir": "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS"
    }
}
```

### **Status Dashboard Widget**
```python
{
    "widget_type": "harvester_stats",
    "title": "GPU Harvester - 10M Mission",
    "metrics": [
        {
            "label": "EKMs Organized",
            "source": "file_count",
            "path": "M:\\MEMORY_ORCHESTRATION\\L9_EKM\\ORGANIZED",
            "pattern": "EKM_*.md",
            "format": "{:,} / 10,000,000"
        },
        {
            "label": "GPU 0 (1080) Usage",
            "source": "nvidia_smi",
            "gpu_id": 0,
            "metric": "utilization.gpu",
            "format": "{}%",
            "threshold_warning": 95,
            "threshold_critical": 98
        },
        {
            "label": "GPU 1 (1650) Usage", 
            "source": "nvidia_smi",
            "gpu_id": 1,
            "metric": "utilization.gpu",
            "format": "{}%"
        },
        {
            "label": "Throughput",
            "source": "calculated",
            "method": "ekms_per_hour",
            "format": "{:,} EKMs/hour",
            "target": 3500
        },
        {
            "label": "ETA to 10M",
            "source": "calculated", 
            "method": "time_remaining",
            "format": "{} days"
        }
    ],
    "refresh_interval": 2000  # 2 seconds
}
```

### **Control Buttons**
```python
[
    {
        "label": "Start GPU Harvester",
        "action": "launch",
        "executable": "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS\\UNIFIED_GPU_HARVESTER.bat",
        "icon": "▶️"
    },
    {
        "label": "Stop Harvester",
        "action": "kill_process",
        "target": "python.exe",
        "working_dir": "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS",
        "icon": "⏹️"
    },
    {
        "label": "View Logs",
        "action": "open_folder",
        "path": "P:\\ECHO_PRIME\\MLS_CLEAN\\ekm_output",
        "icon": "📂"
    },
    {
        "label": "GPU Monitor",
        "action": "execute",
        "command": "nvidia-smi -l 1",
        "icon": "📊"
    },
    {
        "label": "View Organized EKMs",
        "action": "open_folder",
        "path": "M:\\MEMORY_ORCHESTRATION\\L9_EKM\\ORGANIZED",
        "icon": "📚"
    }
]
```

---

## 🔔 NOTIFICATIONS

### **Status Events**
```python
{
    "on_start": {
        "message": "GPU Harvester starting - 10M EKM mission",
        "type": "info"
    },
    "on_venv_create": {
        "message": "First-time setup detected - Installing dependencies (~25 min)",
        "type": "warning",
        "duration": 25
    },
    "on_gpu_optimize": {
        "message": "Optimizing GPU memory - Clearing desktop processes",
        "type": "info"
    },
    "on_harvest_start": {
        "message": "GPU Harvester active - Targeting 3,500 EKMs/hour",
        "type": "success"
    },
    "on_milestone": {
        "trigger": "every_100k",
        "message": "Milestone: {:,} EKMs organized!",
        "type": "success"
    },
    "on_error": {
        "message": "GPU Harvester error - Check logs",
        "type": "error"
    }
}
```

---

## ⚠️ ERROR HANDLING

### **Common Issues**
```python
{
    "venv_creation_failed": {
        "error": "Failed to create virtual environment",
        "solution": "Check Python installation at H:\\Tools\\python.exe",
        "auto_fix": false
    },
    "pytorch_install_failed": {
        "error": "PyTorch CUDA installation failed",
        "solution": "Check internet connection, retry, or install manually",
        "auto_fix": "fallback_to_cpu"
    },
    "gpu_not_found": {
        "error": "NVIDIA GPU not detected",
        "solution": "Check GPU drivers, run nvidia-smi",
        "auto_fix": false
    },
    "out_of_memory": {
        "error": "CUDA out of memory",
        "solution": "Run OPTIMIZE_GPU_MEMORY.bat, close other GPU apps",
        "auto_fix": "reduce_batch_size"
    },
    "script_not_found": {
        "error": "Harvester script not found",
        "solution": "Check path: P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS\\gpu_accelerated_harvester.py",
        "auto_fix": false
    }
}
```

---

## 📝 LOGS AND OUTPUT

### **Log Locations**
```
Console Output: Shown in launcher window
Raw EKMs: P:\ECHO_PRIME\MLS_CLEAN\ekm_output\ekm_*.md
Organized EKMs: M:\MEMORY_ORCHESTRATION\L9_EKM\ORGANIZED\TIER_*\
Embeddings: M:\MEMORY_ORCHESTRATION\EMBEDDINGS_STORE\*.npy
Progress: M:\MEMORY_ORCHESTRATION\GPU_HARVEST_PROGRESS.json
Python Logs: venv_gpu\Lib\site-packages\ (if errors)
```

### **Log Parsing**
```python
# Key log patterns to monitor
patterns = {
    "harvesting": r"🎯 Starting batch harvest of (\d+) topics",
    "success": r"✅ Batch complete: (\d+)/(\d+) successful",
    "duplicate": r"🔍 DUPLICATE DETECTED \(([\d.]+)% similar",
    "quality": r"📊 Quality Score: (TIER_\w+) \(([\d.]+)%",
    "organizing": r"🔄 ORGANIZING BATCH",
    "error": r"❌.*error"
}
```

---

## 🎮 USER EXPERIENCE

### **First-Time User Flow**
```
1. User clicks "GPU Harvester" in MLS
2. Launcher checks for venv → Not found
3. Shows message: "First-time setup - Installing dependencies (25 min)"
4. Progress bar shows download/install progress
5. GPU optimization runs (clears memory)
6. Harvester starts automatically
7. Dashboard shows real-time stats
```

### **Regular User Flow**
```
1. User clicks "GPU Harvester" in MLS
2. Launcher checks for venv → Found
3. GPU optimization runs (5 seconds)
4. Harvester starts immediately
5. Dashboard shows real-time stats
```

---

## 🔐 AUTHORITY LEVEL

```
Authority: 11.0
Access: Full system access required for:
  - Virtual environment creation
  - GPU memory management
  - Process termination (browser cleanup)
  - High priority process execution
```

---

## 📦 DEPLOYMENT CHECKLIST

**For MLS Integration:**
- [ ] Copy launcher to: `P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\`
- [ ] Verify harvester script exists: `gpu_accelerated_harvester.py`
- [ ] Verify organizer script exists: `process_and_organize_ekms.py`
- [ ] Test Python path: `H:\Tools\python.exe --version`
- [ ] Test GPU detection: `nvidia-smi`
- [ ] Add button configuration to MLS
- [ ] Add status widget to dashboard
- [ ] Test first-time setup flow
- [ ] Test regular launch flow
- [ ] Verify log parsing
- [ ] Test error conditions

---

## 🎯 SUCCESS CRITERIA

**Launcher should:**
- ✅ Auto-create venv on first run (no manual steps)
- ✅ Complete first-time setup in <30 minutes
- ✅ Start harvesting in <10 seconds on subsequent runs
- ✅ Show real-time GPU utilization in dashboard
- ✅ Display EKM count and throughput
- ✅ Handle errors gracefully with helpful messages
- ✅ Restart cleanly after stop/crash
- ✅ Free GPU memory before starting

**Performance targets:**
- ✅ 3,500-4,000 EKMs/hour throughput
- ✅ 80-95% GPU utilization on both cards
- ✅ <1% error rate on harvesting
- ✅ 40-50% duplicate detection rate

---

## 📞 SUPPORT INFORMATION

**If issues occur:**
```
1. Check logs in: P:\ECHO_PRIME\MLS_CLEAN\ekm_output\
2. Run nvidia-smi to check GPU status
3. Run OPTIMIZE_GPU_MEMORY.bat manually
4. Delete venv_gpu folder to force fresh install
5. Check Python version: Should be 3.10+
6. Verify CUDA drivers installed: nvidia-smi should show CUDA version
```

---

## 🎖️ INTEGRATION SUMMARY

**Path:** `P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\UNIFIED_GPU_HARVESTER.bat`

**One-liner for Copilot:**
```
Add GPU Harvester button to MLS EKM_HARVESTERS category:
Executable: P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\UNIFIED_GPU_HARVESTER.bat
Icon: ⚡ Orange-red
Features: Auto-setup venv, GPU optimization, 10M EKM target
Status: GPU usage + EKM count + throughput
```

**Quick Copy-Paste for MLS:**
```json
{
  "name": "GPU Harvester (10M Mission)",
  "path": "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS\\UNIFIED_GPU_HARVESTER.bat",
  "icon": "⚡",
  "category": "EKM_HARVESTERS",
  "color": "#FF6B35",
  "auto_setup": true,
  "show_console": true,
  "description": "GPU-accelerated harvester targeting 10M EKMs with auto-setup and optimization"
}
```

---

*Authority Level 11.0 - MLS Integration Specification*
*For: MASTER_LAUNCHER_ULTIMATE Integration*
