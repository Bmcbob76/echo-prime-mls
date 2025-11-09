# 🔧 COPILOT FIX PROMPT - GATEWAY STANDARDIZATION

## OBJECTIVE
Fix all 16 gateway servers to have:
1. Dynamic port configuration (environment variable override)
2. Process naming via setproctitle
3. Auto-restart on crash
4. Consistent main() structure

## CURRENT ISSUES

### BROKEN SERVERS (PORT = 9 incomplete)
- `UNIFIED_MCP_MASTER\unified_mcp_master_http.py` - Line 32: `PORT = 9`
- `MEMORY_ORCHESTRATION_SERVER\memory_orchestration_http.py` - Line 32: `PORT = 9`
- `WINDOWS_GATEWAY\windows_gateway_http.py` - Line 34: `PORT = 9`
- `VOICE_SYSTEM_HUB\voice_system_hub_http.py` - Line 41: `PORT = 9`

### PORT MISMATCHES
- `DEVELOPER_GATEWAY\developer_gateway_http.py` - Set to port 9500, should be 9407
- `GS343_GATEWAY\gs343_gateway_http.py` - Missing PORT constant
- `VSCODE_GATEWAY\vscode_gateway_http.py` - Missing PORT constant
- `OCR_SCREEN\ocr_screen_http.py` - Missing PORT constant

### MISSING FEATURES (ALL SERVERS)
- No setproctitle for process naming
- No dynamic port override via environment
- Inconsistent main() structures

## FIX PATTERN (Apply to ALL 16 servers)

```python
#!/usr/bin/env python3
"""
[SERVER_NAME] - HTTP Gateway
Port: [PORT_NUMBER]
"""
import os
import sys
import logging
import time
import uvicorn
from fastapi import FastAPI

# Process naming
try:
    from setproctitle import setproctitle
    setproctitle("[SERVER_NAME]_Gateway_[PORT]")
except ImportError:
    pass  # Optional dependency

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("[SERVER_NAME]")

# Dynamic port with fallback
DEFAULT_PORT = [PORT_NUMBER]
PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", DEFAULT_PORT)))

app = FastAPI(
    title="[SERVER_NAME] Gateway",
    description="[DESCRIPTION]",
    version="1.0.0"
)

# CORS for Claude Web access
from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.get("/health")
def health():
    return {
        "status": "ok",
        "server": "[SERVER_NAME]",
        "port": PORT,
        "version": "1.0.0"
    }

# [EXISTING ENDPOINTS HERE - DO NOT DELETE]

def main():
    """Main entry with auto-restart on crash"""
    while True:
        try:
            host = os.getenv("HOST", "127.0.0.1")
            logger.info(f"🚀 Starting [SERVER_NAME] on {host}:{PORT}")
            uvicorn.run(
                "filename_without_py:app",
                host=host,
                port=PORT,
                reload=False,
                access_log=False
            )
        except Exception as e:
            logger.error(f"❌ Server crashed: {e}. Restarting in 5s...")
            time.sleep(5)

if __name__ == "__main__":
    main()
```

## COPILOT INSTRUCTIONS

**Fix these 16 files in order:**

1. `UNIFIED_MCP_MASTER\unified_mcp_master_http.py`
   - Change `PORT = 9` to `PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", 9412)))`
   - Add setproctitle import and call
   - Ensure main() has while True auto-restart loop

2. `MEMORY_ORCHESTRATION_SERVER\memory_orchestration_http.py`
   - Change `PORT = 9` to `PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", 9413)))`
   - Add setproctitle import and call
   - Ensure main() has while True auto-restart loop

3. `WINDOWS_GATEWAY\windows_gateway_http.py`
   - Change `PORT = 9` to `PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", 9401)))`
   - Add setproctitle import and call
   - Ensure main() has while True auto-restart loop

4. `VOICE_SYSTEM_HUB\voice_system_hub_http.py`
   - Change `PORT = 9` to `PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", 9402)))`
   - Add setproctitle import and call
   - Ensure main() has while True auto-restart loop

5. `DEVELOPER_GATEWAY\developer_gateway_http.py`
   - Add `PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", 9407)))`
   - Change uvicorn port from 9500 to PORT variable
   - Add setproctitle("DeveloperGateway_9407")

6. `GS343_GATEWAY\gs343_gateway_http.py`
   - Add `PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", 9414)))`
   - Add setproctitle("GS343Gateway_9414")
   - Ensure main() uses PORT variable

7. `VSCODE_GATEWAY\vscode_gateway_http.py`
   - Add `PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", 9415)))`
   - Add setproctitle("VSCodeGateway_9415")
   - Ensure main() uses PORT variable

8. `OCR_SCREEN\ocr_screen_http.py`
   - Add `PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", 9416)))`
   - Add setproctitle("OCRScreen_9416")
   - Ensure main() uses PORT variable

9. **REMAINING 8 SERVERS** - Add setproctitle to:
   - `CRYSTAL_MEMORY_HUB\crystal_memory_hub_http.py` → "CrystalMemory_9400"
   - `WINDOWS_OPERATIONS\windows_operations_http.py` → "WindowsOps_9401"
   - `MASTER_ORCHESTRATOR_HUB\master_orchestrator_http.py` → "MasterOrch_9403"
   - `EPCP3O_AGENT\epcp3o_agent_http.py` → "EPCP3O_9404"
   - `HEALING_ORCHESTRATOR\healing_orchestrator_http.py` → "HealingOrch_9405"
   - `NETWORK_GUARDIAN\network_guardian_http.py` → "NetworkGuard_9406"
   - `DESKTOP_COMMANDER\desktop_commander_http.py` → "DesktopCmd_9408"
   - `TRAINERS_GATEWAY\trainers_gateway_http.py` → "Trainers_9410"
   - `HARVESTERS_GATEWAY\harvesters_gateway_http.py` → "Harvesters_9411"

## CRITICAL RULES

✅ **DO:**
- Keep ALL existing endpoint code
- Preserve ALL imports and dependencies
- Maintain current functionality
- Add code, don't delete
- Use try/except for setproctitle (optional dependency)
- Set process name BEFORE uvicorn.run()

❌ **DON'T:**
- Delete any existing endpoints
- Change FastAPI app configuration (except port)
- Remove CORS middleware
- Modify health check responses
- Change logging setup

## VALIDATION

After fixes, each server should:
1. Show custom process name in Task Manager (not "python.exe")
2. Accept GATEWAY_PORT environment variable override
3. Auto-restart on crash via main() loop
4. Log startup with port number

## PORT ASSIGNMENTS (FINAL)
```
9400 - CRYSTAL_MEMORY_HUB
9401 - WINDOWS_OPERATIONS  
9402 - VOICE_SYSTEM_HUB
9403 - MASTER_ORCHESTRATOR_HUB
9404 - EPCP3O_AGENT
9405 - HEALING_ORCHESTRATOR
9406 - NETWORK_GUARDIAN
9407 - DEVELOPER_GATEWAY
9408 - DESKTOP_COMMANDER
9410 - TRAINERS_GATEWAY
9411 - HARVESTERS_GATEWAY
9412 - UNIFIED_MCP_MASTER
9413 - MEMORY_ORCHESTRATION_SERVER
9414 - GS343_GATEWAY
9415 - VSCODE_GATEWAY
9416 - OCR_SCREEN
```

## INSTALL SETPROCTITLE

Before testing, install:
```powershell
H:\Tools\python.exe -m pip install setproctitle --break-system-packages
```
