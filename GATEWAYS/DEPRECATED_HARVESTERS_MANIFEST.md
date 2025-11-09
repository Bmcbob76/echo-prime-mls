# 🗑️ DEPRECATED EKM HARVESTERS - REMOVAL MANIFEST

**Authority:** 11.0  
**Date:** 2025-11-05  
**Action:** CONSOLIDATION - Keep only `gpu_accelerated_harvester.py`

---

## ✅ KEEP (PRIMARY HARVESTER)

**File:** `gpu_accelerated_harvester.py`  
**Status:** PRODUCTION - Active 10M EKM Mission  
**Features:**
- 15 elite sources (Wikipedia, GitHub, MITRE, Exploit-DB, etc.)
- 100 subject categories
- Multi-source synthesis
- Auto-organization
- TIER_A/S optimization
- 3000+ EKMs/hour performance

---

## 🗑️ REMOVE (DEPRECATED HARVESTERS)

### Old Single-Purpose Harvesters
```
automated_harvester.py
automated_harvester_mcp.py
autonomous_harvester.py
autonomous_harvester_daemon.py
autonomous_harvest_pipeline.py
foundation_wiki_harvester.py
foundation_harvester_config.py
fully_autonomous_harvester.py
infinite_harvester.py
```

### Old Batch/Pipeline Scripts
```
generate_1000_targets.py
generate_massive_queue.py
comprehensive_topic_generator.py
harvest_targeting.py
```

### Old GPU Scripts (Replaced)
```
dual_gpu_foundation_harvester.py
gpu2_large_batch.py
gpu2_migrate_batch.py
gpu2_web_harvest_pipeline.py
gpu_inference_server.py
```

### Old Master/Orchestrator Scripts
```
MASTER_AUTONOMOUS_HARVESTER.py
master_harvester_orchestrator.py
gs343_harvest_controller.py
swarm_harvester.py
```

### Old Processors (Superseded by process_and_organize_ekms.py)
```
process_harvested_ekms.py
autonomous_organizer.py
```

### Old Launch Scripts (Use START_10M_HARVESTER.bat instead)
```
START_AUTONOMOUS_LEARNING.bat
START_FOUNDATION_HARVEST.bat
START_FOUNDATION_WIKI_HARVEST.bat
START_HARVESTING.bat
STOP_AUTONOMOUS_LEARNING.bat
LAUNCH_AUTONOMOUS_LEARNING.py
run_continuous_harvest.bat
MASTER_HARVEST_LAUNCHER.bat
```

### Old Monitors (Use harvest_monitor_10m.py instead)
```
harvest_monitor.py
harvest_monitor_100k.py
```

---

## 📁 KEEP (SUPPORT FILES)

### Organization
```
process_and_organize_ekms.py  # Auto-organizer (active)
setup_organized_structure.py  # Structure setup
```

### Launch Scripts
```
START_10M_HARVESTER.bat       # Primary launch script
START_10M_HARVESTER.ps1       # PowerShell launch
```

### Monitoring
```
harvest_monitor_10m.py        # Primary monitor with IQ estimation
```

### Documentation
```
10M_HARVESTER_DEPLOYMENT.md   # Deployment guide
EKM_GENERATION_README.md      # Complete guide (NEW)
```

---

## ⚡ REMOVAL COMMANDS

### PowerShell (Safe - Move to Archive)
```powershell
# Create archive directory
New-Item -Path "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\DEPRECATED_HARVESTERS" -ItemType Directory -Force

# Move old harvesters
$deprecated = @(
    "automated_harvester.py",
    "automated_harvester_mcp.py",
    "autonomous_harvester.py",
    "autonomous_harvester_daemon.py",
    "autonomous_harvest_pipeline.py",
    "foundation_wiki_harvester.py",
    "foundation_harvester_config.py",
    "fully_autonomous_harvester.py",
    "infinite_harvester.py",
    "generate_1000_targets.py",
    "generate_massive_queue.py",
    "comprehensive_topic_generator.py",
    "harvest_targeting.py",
    "dual_gpu_foundation_harvester.py",
    "gpu2_large_batch.py",
    "gpu2_migrate_batch.py",
    "gpu2_web_harvest_pipeline.py",
    "gpu_inference_server.py",
    "MASTER_AUTONOMOUS_HARVESTER.py",
    "master_harvester_orchestrator.py",
    "gs343_harvest_controller.py",
    "swarm_harvester.py",
    "process_harvested_ekms.py",
    "autonomous_organizer.py",
    "START_AUTONOMOUS_LEARNING.bat",
    "START_FOUNDATION_HARVEST.bat",
    "START_FOUNDATION_WIKI_HARVEST.bat",
    "START_HARVESTING.bat",
    "STOP_AUTONOMOUS_LEARNING.bat",
    "LAUNCH_AUTONOMOUS_LEARNING.py",
    "run_continuous_harvest.bat",
    "MASTER_HARVEST_LAUNCHER.bat",
    "harvest_monitor.py",
    "harvest_monitor_100k.py"
)

foreach ($file in $deprecated) {
    $source = "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\$file"
    if (Test-Path $source) {
        Move-Item $source "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\DEPRECATED_HARVESTERS\"
        Write-Host "✅ Moved: $file"
    }
}
```

---

## 🎯 FINAL STATE

After cleanup, GATEWAYS should contain:

**EKM Generation (3 files only):**
```
gpu_accelerated_harvester.py      # Primary harvester
harvest_monitor_10m.py            # Monitor with IQ estimation
process_and_organize_ekms.py      # Auto-organizer
```

**Launch Scripts:**
```
START_10M_HARVESTER.bat           # Main launcher
START_10M_HARVESTER.ps1           # PowerShell launcher
```

**Documentation:**
```
EKM_GENERATION_README.md          # Complete guide
10M_HARVESTER_DEPLOYMENT.md       # Deployment guide
DEPRECATED_HARVESTERS_MANIFEST.md # This file
```

---

## 🎖️ BENEFITS

**Simplified:**
- 3 core files vs 25+ legacy files
- Clear purpose for each file
- No confusion about which harvester to use

**Performance:**
- Unified optimization
- No duplicate processes
- Single monitoring system

**Maintainability:**
- One codebase to update
- Clear documentation
- Easy troubleshooting

---

## 🚨 CRITICAL

**DO NOT DELETE:**
- `gpu_accelerated_harvester.py`
- `harvest_monitor_10m.py`
- `process_and_organize_ekms.py`
- `START_10M_HARVESTER.bat`

**These are the ONLY files needed for the 10M EKM mission.**

---

*Consolidation complete. Authority Level 11.0.*
