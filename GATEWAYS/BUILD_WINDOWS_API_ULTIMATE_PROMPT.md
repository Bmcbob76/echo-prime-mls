# 🎖️ WINDOWS API ULTIMATE - BUILD PROMPT FOR CLINE

**Authority Level:** 11.0  
**Commander:** Bobby Don McWilliams II  
**Mission:** Build complete Windows API with 250+ endpoints

---

## 🎯 MISSION OBJECTIVE

**Build a comprehensive Windows API REST server that makes EVERYTHING possible.**

**Philosophy:** "I want something done → The tool is available"

**Why:** No limits. If Windows can do it, the API should expose it.

---

## 📋 REQUIREMENTS

### CRITICAL RULES
- ✅ Use `H:\Tools\python.exe` (ALWAYS full path)
- ✅ Save to: `P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\WINDOWS_API_SERVER\windows_api_ultimate.py`
- ✅ Use Desktop Commander tools (write_file, edit_block)
- ✅ NO stubs or mocks - real, working code only
- ✅ FastAPI framework (already familiar)
- ✅ Port: 8000
- ✅ Full error handling on every endpoint
- ✅ Comprehensive docstrings
- ✅ Auto-start capability

### PYTHON PACKAGES REQUIRED
```python
fastapi
uvicorn
psutil
pydantic
pywin32  # Windows-specific operations
wmi      # Windows Management Instrumentation
winreg   # Registry access (built-in)
```

---

## 🔧 ENDPOINT CATALOG - 250+ TOTAL

### TIER 0: CORE SYSTEM (10 endpoints)
```
GET  /health                          - Health check + endpoint count
GET  /api/endpoints                   - List all available endpoints
GET  /system/info                     - Complete system information
GET  /system/stats                    - CPU/memory/disk stats
GET  /system/uptime                   - System uptime
GET  /system/environment              - Environment variables
GET  /system/users                    - Logged in users
GET  /system/timezone                 - Timezone information
POST /system/shutdown                 - Shutdown system
POST /system/restart                  - Restart system
```

### TIER 1: PROCESS MANAGEMENT (30 endpoints)
```
GET  /process/list                    - List all processes
GET  /process/list/detailed           - Detailed process list with memory/CPU
GET  /process/info/{pid}              - Get process details
GET  /process/threads/{pid}           - Get process threads
GET  /process/memory/{pid}            - Process memory info
GET  /process/io/{pid}                - Process I/O counters
GET  /process/connections/{pid}       - Network connections for process
GET  /process/environment/{pid}       - Process environment variables
GET  /process/children/{pid}          - Child processes
GET  /process/parent/{pid}            - Parent process
POST /process/kill/{pid}              - Kill process by PID
POST /process/terminate/{pid}         - Terminate process gracefully
POST /process/suspend/{pid}           - Suspend process
POST /process/resume/{pid}            - Resume suspended process
POST /process/priority/{pid}          - Set process priority
POST /process/affinity/{pid}          - Set CPU affinity
POST /process/start                   - Start new process
GET  /process/search                  - Search processes by name
GET  /process/tree                    - Process tree visualization
GET  /process/performance             - Process performance metrics
GET  /process/handles/{pid}           - Open handles
GET  /process/modules/{pid}           - Loaded modules/DLLs
GET  /process/cmdline/{pid}           - Command line arguments
GET  /process/cwd/{pid}               - Current working directory
GET  /process/username/{pid}          - Process owner username
POST /process/inject/{pid}            - Memory injection (advanced)
GET  /process/monitor/start           - Start process monitoring
GET  /process/monitor/stop            - Stop process monitoring
GET  /process/monitor/data            - Get monitoring data
GET  /process/limits/{pid}            - Process resource limits
```

### TIER 2: FILE SYSTEM (40 endpoints)
```
GET  /file/read                       - Read file contents
POST /file/write                      - Write file contents
POST /file/append                     - Append to file
POST /file/delete                     - Delete file
POST /file/copy                       - Copy file
POST /file/move                       - Move/rename file
GET  /file/exists                     - Check file exists
GET  /file/info                       - File metadata (size, dates, etc)
GET  /file/hash                       - Calculate file hash (MD5/SHA256)
GET  /file/permissions                - Get file permissions
POST /file/permissions                - Set file permissions
GET  /file/owner                      - Get file owner
POST /file/owner                      - Set file owner
POST /file/attributes                 - Set file attributes (hidden, readonly, etc)
GET  /file/attributes                 - Get file attributes
POST /directory/create                - Create directory
POST /directory/delete                - Delete directory (recursive option)
GET  /directory/list                  - List directory contents
GET  /directory/tree                  - Directory tree structure
GET  /directory/size                  - Calculate directory size
POST /directory/copy                  - Copy directory recursively
POST /directory/move                  - Move directory
GET  /directory/exists                - Check directory exists
GET  /drive/list                      - List all drives
GET  /drive/info                      - Drive information (type, size, free space)
GET  /drive/usage                     - Drive usage statistics
POST /drive/eject                     - Eject removable drive
GET  /file/search                     - Search for files
GET  /file/recent                     - Recently modified files
GET  /file/largest                    - Largest files on system
GET  /file/duplicates                 - Find duplicate files
POST /file/compress                   - Compress file/folder (ZIP)
POST /file/decompress                 - Decompress archive
GET  /file/type                       - Detect file type (MIME)
POST /file/encrypt                    - Encrypt file
POST /file/decrypt                    - Decrypt file
GET  /path/resolve                    - Resolve relative to absolute path
GET  /path/normalize                  - Normalize path
GET  /temp/create                     - Create temporary file
GET  /temp/directory                  - Create temporary directory
```

### TIER 3: REGISTRY OPERATIONS (30 endpoints)
```
GET  /registry/read                   - Read registry value
POST /registry/write                  - Write registry value
POST /registry/delete                 - Delete registry key/value
GET  /registry/exists                 - Check if key exists
GET  /registry/list/keys              - List subkeys
GET  /registry/list/values            - List values in key
GET  /registry/export                 - Export registry key
POST /registry/import                 - Import registry file
GET  /registry/hives                  - List registry hives
GET  /registry/search                 - Search registry
POST /registry/backup                 - Backup registry key
POST /registry/restore                - Restore registry key
GET  /registry/type                   - Get value type
POST /registry/permissions            - Set registry permissions
GET  /registry/permissions            - Get registry permissions
GET  /registry/owner                  - Get key owner
POST /registry/owner                  - Set key owner
GET  /registry/tree                   - Registry tree structure
GET  /registry/compare                - Compare registry keys
POST /registry/monitor/start          - Monitor registry changes
GET  /registry/monitor/stop           - Stop monitoring
GET  /registry/monitor/changes        - Get detected changes
GET  /registry/startup/programs       - List startup programs
POST /registry/startup/add            - Add startup program
POST /registry/startup/remove         - Remove startup program
GET  /registry/uninstall/programs     - List installed programs
GET  /registry/windows/version        - Windows version from registry
GET  /registry/user/preferences       - User preferences
POST /registry/user/preferences       - Set user preferences
GET  /registry/system/policies        - System policies
```

### TIER 4: SERVICE CONTROL (25 endpoints)
```
GET  /service/list                    - List all services
GET  /service/list/running            - List running services
GET  /service/list/stopped            - List stopped services
GET  /service/info/{name}             - Service details
GET  /service/status/{name}           - Service status
POST /service/start/{name}            - Start service
POST /service/stop/{name}             - Stop service
POST /service/restart/{name}          - Restart service
POST /service/pause/{name}            - Pause service
POST /service/resume/{name}           - Resume service
POST /service/enable/{name}           - Enable service
POST /service/disable/{name}          - Disable service
GET  /service/config/{name}           - Service configuration
POST /service/config/{name}           - Modify service config
GET  /service/dependencies/{name}     - Service dependencies
GET  /service/dependents/{name}       - Services depending on this
POST /service/create                  - Create new service
POST /service/delete/{name}           - Delete service
GET  /service/startup/{name}          - Startup type
POST /service/startup/{name}          - Set startup type
GET  /service/account/{name}          - Service account
POST /service/account/{name}          - Change service account
GET  /service/recovery/{name}         - Recovery options
POST /service/recovery/{name}         - Set recovery options
GET  /service/monitor/start           - Monitor service changes
```

### TIER 5: NETWORK OPERATIONS (30 endpoints)
```
GET  /network/interfaces              - List network interfaces
GET  /network/interface/{name}        - Interface details
GET  /network/connections             - Active network connections
GET  /network/connections/listening   - Listening ports
GET  /network/connections/established - Established connections
GET  /network/stats                   - Network statistics
GET  /network/bandwidth               - Bandwidth usage
GET  /network/ip/public               - Public IP address
GET  /network/ip/local                - Local IP addresses
GET  /network/dns/servers             - DNS servers
POST /network/dns/flush               - Flush DNS cache
GET  /network/routing/table           - Routing table
GET  /network/arp/table               - ARP cache
POST /network/ping                    - Ping host
POST /network/traceroute              - Traceroute to host
POST /network/portscan                - Scan ports on host
GET  /network/firewall/rules          - Firewall rules
POST /network/firewall/add            - Add firewall rule
POST /network/firewall/remove         - Remove firewall rule
GET  /network/proxy/settings          - Proxy configuration
POST /network/proxy/settings          - Set proxy configuration
GET  /network/wifi/networks           - Available WiFi networks
POST /network/wifi/connect            - Connect to WiFi
GET  /network/adapter/status          - Adapter status
POST /network/adapter/enable          - Enable adapter
POST /network/adapter/disable         - Disable adapter
GET  /network/speed/test              - Network speed test
GET  /network/latency                 - Network latency
POST /network/share/create            - Create network share
GET  /network/share/list              - List network shares
```

### TIER 6: HARDWARE & DRIVERS (25 endpoints)
```
GET  /hardware/cpu                    - CPU information
GET  /hardware/cpu/cores              - CPU core details
GET  /hardware/cpu/temperature        - CPU temperature
GET  /hardware/memory                 - Memory/RAM information
GET  /hardware/motherboard            - Motherboard information
GET  /hardware/bios                   - BIOS information
GET  /hardware/gpu                    - GPU information
GET  /hardware/disks                  - Physical disks
GET  /hardware/disk/{id}/smart        - SMART disk data
GET  /hardware/usb/devices            - USB devices
GET  /hardware/pci/devices            - PCI devices
GET  /hardware/monitors               - Connected monitors
GET  /hardware/printers               - Installed printers
GET  /hardware/audio/devices          - Audio devices
GET  /hardware/battery                - Battery information
GET  /hardware/sensors                - Hardware sensors
GET  /driver/list                     - List installed drivers
GET  /driver/info/{name}              - Driver details
POST /driver/enable/{name}            - Enable driver
POST /driver/disable/{name}           - Disable driver
POST /driver/update/{name}            - Update driver
POST /driver/uninstall/{name}         - Uninstall driver
GET  /device/list                     - List all devices
GET  /device/info/{id}                - Device details
POST /device/disable/{id}             - Disable device
```

### TIER 7: PERFORMANCE & MONITORING (25 endpoints)
```
GET  /performance/cpu/usage           - Real-time CPU usage
GET  /performance/cpu/history         - CPU usage history
GET  /performance/memory/usage        - Memory usage
GET  /performance/memory/history      - Memory history
GET  /performance/disk/io             - Disk I/O statistics
GET  /performance/disk/usage          - Disk usage by process
GET  /performance/network/io          - Network I/O statistics
GET  /performance/gpu/usage           - GPU usage
GET  /performance/temperature         - System temperatures
GET  /performance/fans                - Fan speeds
GET  /performance/power               - Power consumption
GET  /performance/top/cpu             - Top CPU processes
GET  /performance/top/memory          - Top memory processes
GET  /performance/top/disk            - Top disk I/O processes
GET  /performance/top/network         - Top network processes
GET  /performance/alerts              - Performance alerts
POST /performance/monitor/start       - Start monitoring
POST /performance/monitor/stop        - Stop monitoring
GET  /performance/monitor/data        - Get monitoring data
GET  /performance/counters            - Performance counters list
GET  /performance/counter/{name}      - Specific counter value
POST /performance/threshold/set       - Set alert threshold
GET  /performance/bottlenecks         - Detect bottlenecks
GET  /performance/recommendations     - Performance recommendations
GET  /performance/baseline            - Baseline metrics
```

### TIER 8: EVENT LOGS & SECURITY (20 endpoints)
```
GET  /eventlog/list                   - List event logs
GET  /eventlog/read/{log}             - Read event log entries
GET  /eventlog/read/{log}/latest      - Latest entries
GET  /eventlog/search/{log}           - Search event log
GET  /eventlog/clear/{log}            - Clear event log
GET  /eventlog/export/{log}           - Export event log
GET  /eventlog/stats/{log}            - Event log statistics
GET  /security/users                  - List users
GET  /security/groups                 - List groups
GET  /security/user/{name}            - User details
POST /security/user/create            - Create user
POST /security/user/delete            - Delete user
POST /security/user/password          - Change password
GET  /security/permissions/{path}     - Get ACL
POST /security/permissions/{path}     - Set ACL
GET  /security/audit                  - Audit policies
POST /security/audit                  - Set audit policies
GET  /security/firewall/status        - Firewall status
POST /security/firewall/enable        - Enable firewall
POST /security/firewall/disable       - Disable firewall
```

### TIER 9: SCHEDULED TASKS (15 endpoints)
```
GET  /task/list                       - List scheduled tasks
GET  /task/info/{name}                - Task details
POST /task/create                     - Create scheduled task
POST /task/delete/{name}              - Delete task
POST /task/enable/{name}              - Enable task
POST /task/disable/{name}             - Disable task
POST /task/run/{name}                 - Run task now
POST /task/stop/{name}                - Stop running task
GET  /task/history/{name}             - Task run history
GET  /task/status/{name}              - Task status
POST /task/trigger/add                - Add trigger to task
POST /task/action/add                 - Add action to task
GET  /task/schedule                   - Task schedule
POST /task/schedule                   - Modify schedule
GET  /task/running                    - Currently running tasks
```

### TIER 10: WINDOWS FEATURES (20 endpoints)
```
GET  /windows/version                 - Windows version details
GET  /windows/features                - Installed Windows features
POST /windows/feature/enable          - Enable Windows feature
POST /windows/feature/disable         - Disable Windows feature
GET  /windows/updates                 - Available updates
POST /windows/update/install          - Install updates
POST /windows/update/check            - Check for updates
GET  /windows/license                 - Windows license info
GET  /windows/activation              - Activation status
GET  /clipboard/get                   - Get clipboard content
POST /clipboard/set                   - Set clipboard content
POST /screenshot/capture              - Capture screenshot
POST /screenshot/window               - Capture specific window
GET  /desktop/wallpaper               - Get wallpaper path
POST /desktop/wallpaper               - Set wallpaper
GET  /display/settings                - Display settings
POST /display/settings                - Change display settings
GET  /audio/volume                    - System volume
POST /audio/volume                    - Set system volume
POST /audio/mute                      - Mute/unmute audio
```

### TIER 11: POWER MANAGEMENT (10 endpoints)
```
GET  /power/scheme                    - Current power scheme
POST /power/scheme                    - Set power scheme
GET  /power/schemes                   - Available power schemes
POST /power/sleep                     - Put system to sleep
POST /power/hibernate                 - Hibernate system
GET  /power/battery                   - Battery status
GET  /power/settings                  - Power settings
POST /power/settings                  - Modify power settings
GET  /power/wakeup/timers             - Scheduled wake timers
POST /power/wakeup/schedule           - Schedule system wake
```

### TIER 12: USER & SESSION (15 endpoints)
```
GET  /session/current                 - Current session info
GET  /session/list                    - All sessions
POST /session/lock                    - Lock workstation
POST /session/unlock                  - Unlock workstation
POST /session/logoff                  - Log off user
POST /session/switch                  - Switch user
GET  /session/idle/time               - Idle time
GET  /user/current                    - Current user details
GET  /user/profile                    - User profile path
GET  /user/groups/{user}              - User group membership
POST /user/groups/{user}/add          - Add user to group
POST /user/groups/{user}/remove       - Remove from group
GET  /user/privileges                 - User privileges
GET  /user/settings                   - User settings
POST /user/settings                   - Modify user settings
```

---

## 🚀 BONUS ENDPOINTS - AUTONOMOUS DESKTOP CONTROL (30+)

**For complete autonomous operation:**

### AUTOMATION & SCRIPTING
```
POST /script/execute/powershell       - Execute PowerShell script
POST /script/execute/python           - Execute Python script
POST /script/execute/batch            - Execute batch file
POST /script/schedule                 - Schedule script execution
GET  /script/running                  - List running scripts
POST /script/stop                     - Stop running script
```

### APPLICATION CONTROL
```
POST /app/launch                      - Launch application
POST /app/close/{name}                - Close application
GET  /app/list/running                - Running applications
GET  /app/list/installed              - Installed applications
POST /app/install                     - Install application
POST /app/uninstall                   - Uninstall application
GET  /app/window/list                 - List windows
POST /app/window/minimize             - Minimize window
POST /app/window/maximize             - Maximize window
POST /app/window/close                - Close window
POST /app/window/focus                - Focus window
```

### INPUT AUTOMATION
```
POST /input/keyboard/type             - Type text
POST /input/keyboard/press            - Press key
POST /input/mouse/move                - Move mouse
POST /input/mouse/click               - Mouse click
POST /input/mouse/scroll              - Scroll wheel
```

### NOTIFICATION & ALERTS
```
POST /notification/show               - Show Windows notification
POST /notification/toast              - Show toast notification
POST /alert/sound                     - Play alert sound
POST /alert/message                   - Show message box
```

### SYSTEM STATE MANAGEMENT
```
POST /state/save                      - Save system state
POST /state/restore                   - Restore system state
GET  /state/history                   - State history
POST /backup/create                   - Create system backup
POST /backup/restore                  - Restore from backup
GET  /backup/list                     - List backups
```

### WEB & BROWSER CONTROL
```
POST /browser/open                    - Open URL in browser
POST /browser/close                   - Close browser
GET  /browser/history                 - Browser history
POST /browser/clear/history           - Clear browser history
POST /browser/clear/cache             - Clear browser cache
```

---

## 📝 IMPLEMENTATION STRUCTURE

```python
# File structure
windows_api_ultimate.py          # Main file (all endpoints)
requirements.txt                 # Package dependencies
start_server.bat                 # Windows startup script
README.md                        # Documentation

# Code structure per endpoint:
@app.METHOD("/path")
async def function_name():
    '''
    Comprehensive docstring
    
    Returns:
        JSON response with:
        - success: bool
        - data: dict
        - error: str (if applicable)
    '''
    try:
        # Implementation
        # Real code, no stubs
        # Full error handling
        return {"success": True, "data": result}
    except Exception as e:
        logger.error(f"Error: {e}")
        return {"success": False, "error": str(e)}
```

---

## ✅ SUCCESS CRITERIA

1. **All 250+ endpoints implemented**
2. **Each endpoint has real, working code**
3. **Comprehensive error handling**
4. **Full docstrings**
5. **Server starts successfully on port 8000**
6. **Test script verifies major endpoints work**
7. **Auto-start configuration**
8. **Complete documentation**

---

## 🎯 DELIVERABLES

**Files to create:**
1. `windows_api_ultimate.py` - Main API server
2. `requirements.txt` - Python dependencies
3. `start_server.bat` - Startup script
4. `test_api.py` - Test suite
5. `README.md` - Complete documentation
6. `ENDPOINTS.md` - Endpoint reference guide

**Location:** `P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\WINDOWS_API_SERVER\`

---

## 🔧 WORKFLOW

1. **Create directory structure**
2. **Build main API file** (chunk by tier, use edit_block)
3. **Test each tier as you build**
4. **Create supporting files**
5. **Verify server starts**
6. **Test critical endpoints**
7. **Store completion in memory** (memorch_store, L2, tags: windows-api, complete, authority-11)

---

## 🎖️ COMMANDER'S NOTES

**Philosophy:** "I want something done → The tool is available"

**This is not optional. Build it complete.**

**No stubs. No mocks. Real code only.**

**Authority Level 11.0 - Maximum Priority.**

---

**Execute this mission, Cline. Report when complete.**
