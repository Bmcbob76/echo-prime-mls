# 🎖️ COPILOT INTEGRATION - QUICK REFERENCE
**For:** Adding GPU Harvester to MLS  
**Authority:** 11.0

---

## 📍 PRIMARY PATH

```
P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\UNIFIED_GPU_HARVESTER.bat
```

---

## 🚀 QUICK SPECS FOR COPILOT

### **Tell Copilot:**

```
Add new launcher to MLS:

Name: GPU Harvester (10M Mission)
Path: P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\UNIFIED_GPU_HARVESTER.bat
Category: EKM_HARVESTERS
Icon: ⚡ (or GPU icon)
Color: #FF6B35 (orange-red)
Priority: High
Show Console: Yes

Features:
- Auto-creates Python venv on first run (25 min one-time setup)
- Auto-installs: PyTorch CUDA, sentence-transformers, FAISS, Phi-2
- Optimizes GPU memory before each run
- Targets 10M EKMs at 3,500-4,000 EKMs/hour
- Dual-GPU: GTX 1080 (FAISS + Phi-2) + GTX 1650 (embeddings)

Status Monitoring:
- Track: M:\MEMORY_ORCHESTRATION\L9_EKM\ORGANIZED\*.md (EKM count)
- GPU 0 usage: nvidia-smi (GTX 1080)
- GPU 1 usage: nvidia-smi (GTX 1650)
- Throughput: Calculate EKMs/hour from file count

Logs:
- Raw output: P:\ECHO_PRIME\MLS_CLEAN\ekm_output\
- Organized: M:\MEMORY_ORCHESTRATION\L9_EKM\ORGANIZED\

First run: 25 minutes (downloads dependencies)
Later runs: Instant start
```

---

## 📋 FULL INTEGRATION SPEC

**For detailed implementation:**
```
P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\MLS_INTEGRATION_SPEC.md
```

**Contains:**
- Complete JSON configuration
- Status widget specifications
- Error handling patterns
- Log parsing rules
- Dashboard integration code
- 456 lines of technical specs

---

## 🎯 MINIMAL JSON (Copy-Paste)

```json
{
  "id": "gpu_harvester_10m",
  "name": "GPU Harvester (10M Mission)",
  "category": "EKM_HARVESTERS",
  "executable": "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS\\UNIFIED_GPU_HARVESTER.bat",
  "working_directory": "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS",
  "icon": "⚡",
  "color": "#FF6B35",
  "priority": "high",
  "show_console": true,
  "auto_setup": true,
  "description": "GPU-accelerated EKM harvester. Auto-setup, dual-GPU optimization, 10M target.",
  "first_run_time": "25 minutes",
  "normal_run_time": "instant"
}
```

---

## 📊 DASHBOARD METRICS

**Monitor these:**
```python
EKM Count: Count files in M:\MEMORY_ORCHESTRATION\L9_EKM\ORGANIZED\**\EKM_*.md
GPU 0 Usage: nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits -i 0
GPU 1 Usage: nvidia-smi --query-gpu=utilization.gpu --format=csv,noheader,nounits -i 1
Throughput: (Current EKM count - Previous count) / Time elapsed * 3600
```

---

## ⚡ QUICK BUTTONS

**Add these controls:**
```
▶️ Start GPU Harvester → Launch UNIFIED_GPU_HARVESTER.bat
⏹️ Stop Harvester → Kill python.exe in GATEWAYS directory
📂 View Logs → Open P:\ECHO_PRIME\MLS_CLEAN\ekm_output
📊 GPU Monitor → Run: nvidia-smi -l 1
📚 View EKMs → Open M:\MEMORY_ORCHESTRATION\L9_EKM\ORGANIZED
```

---

## 🎨 UI SUGGESTIONS

**Layout:**
```
┌─────────────────────────────────────────┐
│  ⚡ GPU HARVESTER (10M Mission)         │
├─────────────────────────────────────────┤
│  Status: ⚫ Stopped / 🟢 Running        │
│  Progress: 45,234 / 10,000,000 EKMs     │
│  Throughput: 3,847 EKMs/hour            │
│  GPU 0 (1080): 87%  GPU 1 (1650): 82%  │
│  ETA: 98 days remaining                 │
├─────────────────────────────────────────┤
│  [▶️ Start] [⏹️ Stop] [📊 Monitor]     │
│  [📂 Logs] [📚 View EKMs]               │
└─────────────────────────────────────────┘
```

---

## 🔔 NOTIFICATION TRIGGERS

```
First-time setup detected → "Installing dependencies (25 min)"
GPU optimization running → "Clearing GPU memory..."
Harvester started → "GPU Harvester active - 3,500 EKMs/hour target"
Every 100K EKMs → "Milestone: 100,000 EKMs organized!"
Error detected → "GPU Harvester error - Check logs"
```

---

## ✅ TESTING CHECKLIST

**Before deploying to MLS:**
- [ ] Run: UNIFIED_GPU_HARVESTER.bat (test first-time setup)
- [ ] Verify: Venv created at P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\venv_gpu
- [ ] Check: GPU memory cleared (nvidia-smi before/after)
- [ ] Confirm: Harvester starts and creates EKMs
- [ ] Test: Stop button kills process cleanly
- [ ] Verify: Status metrics update correctly
- [ ] Check: Logs accessible via button
- [ ] Test: Restart after stop works

---

## 🎖️ ONE-LINER FOR COMMANDER

**To tell Copilot:**

```
Add GPU Harvester to MLS: Path is P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\UNIFIED_GPU_HARVESTER.bat - Auto-setup launcher with GPU optimization, targets 10M EKMs at 3,500/hour, dual-GPU (1080+1650), category EKM_HARVESTERS, show console, orange icon, tracks progress in M:\MEMORY_ORCHESTRATION\L9_EKM\ORGANIZED - First run takes 25 min for setup, instant after. Full spec at MLS_INTEGRATION_SPEC.md
```

---

*Ready for MLS integration - Authority Level 11.0*
