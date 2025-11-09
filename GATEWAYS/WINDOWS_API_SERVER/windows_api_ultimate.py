"""
🎖️ WINDOWS API ULTIMATE - Complete Windows Control API
Authority Level: 11.0
Commander: Bobby Don McWilliams II
Mission: Build complete Windows API with 250+ endpoints

Philosophy: "I want something done → The tool is available"
"""

import os
import sys
import logging
import time
import platform
import socket
import psutil
import winreg
import wmi
import win32service
import win32con
import win32api
import win32security
import win32process
import win32event
import win32com.client
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('windows_api.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("windows_api_ultimate")

# Initialize FastAPI app
app = FastAPI(
    title="Windows API Ultimate",
    description="Complete Windows Control API - 250+ Endpoints",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
endpoint_count = 0
start_time = time.time()
wmi_connection = None

def get_wmi_connection():
    """Get WMI connection (cached)"""
    global wmi_connection
    if wmi_connection is None:
        try:
            wmi_connection = wmi.WMI()
        except Exception as e:
            logger.error(f"Failed to connect to WMI: {e}")
            return None
    return wmi_connection

# Pydantic models for request/response
class HealthResponse(BaseModel):
    status: str
    version: str
    uptime: float
    endpoint_count: int
    system_info: Dict[str, Any]

class SystemInfoResponse(BaseModel):
    platform: str
    version: str
    architecture: str
    hostname: str
    processor: str
    total_memory: int
    available_memory: int
    boot_time: str
    users: List[Dict[str, Any]]

class ErrorResponse(BaseModel):
    success: bool = False
    error: str

class SuccessResponse(BaseModel):
    success: bool = True
    data: Dict[str, Any]

# ============================================================================
# TIER 0: CORE SYSTEM ENDPOINTS (10 endpoints)
# ============================================================================

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """
    Health check endpoint with system information and endpoint count
    
    Returns:
        HealthResponse: System health status and statistics
    """
    try:
        # Calculate uptime
        uptime_seconds = time.time() - start_time
        
        # Get system information
        system_info = {
            "platform": platform.platform(),
            "version": platform.version(),
            "architecture": platform.architecture()[0],
            "hostname": socket.gethostname(),
            "processor": platform.processor(),
            "total_memory": psutil.virtual_memory().total,
            "available_memory": psutil.virtual_memory().available,
            "boot_time": datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            "users": [user._asdict() for user in psutil.users()]
        }
        
        return HealthResponse(
            status="healthy",
            version="1.0.0",
            uptime=uptime_seconds,
            endpoint_count=endpoint_count,
            system_info=system_info
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/endpoints")
async def list_all_endpoints():
    """
    List all available API endpoints
    
    Returns:
        List of all registered endpoints with methods and paths
    """
    try:
        endpoints = []
        for route in app.routes:
            if hasattr(route, "methods") and hasattr(route, "path"):
                endpoints.append({
                    "path": route.path,
                    "methods": list(route.methods),
                    "name": getattr(route, "name", "N/A")
                })
        
        # Update global endpoint count
        global endpoint_count
        endpoint_count = len(endpoints)
        
        return {
            "success": True,
            "data": {
                "total_endpoints": endpoint_count,
                "endpoints": endpoints
            }
        }
    except Exception as e:
        logger.error(f"Failed to list endpoints: {e}")
        return {"success": False, "error": str(e)}

@app.get("/system/info", response_model=SystemInfoResponse)
async def get_system_info():
    """
    Get complete system information
    
    Returns:
        SystemInfoResponse: Detailed system information
    """
    try:
        # Get basic system info
        system_info = {
            "platform": platform.platform(),
            "version": platform.version(),
            "architecture": platform.architecture()[0],
            "hostname": socket.gethostname(),
            "processor": platform.processor(),
            "total_memory": psutil.virtual_memory().total,
            "available_memory": psutil.virtual_memory().available,
            "boot_time": datetime.fromtimestamp(psutil.boot_time()).isoformat(),
            "users": [user._asdict() for user in psutil.users()]
        }
        
        return SystemInfoResponse(**system_info)
    except Exception as e:
        logger.error(f"Failed to get system info: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/system/stats")
async def get_system_stats():
    """
    Get CPU, memory, and disk statistics
    
    Returns:
        Current system resource usage statistics
    """
    try:
        # CPU stats
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_times = psutil.cpu_times_percent(interval=1)._asdict()
        
        # Memory stats
        memory = psutil.virtual_memory()._asdict()
        swap = psutil.swap_memory()._asdict()
        
        # Disk stats
        disk_usage = psutil.disk_usage('/')._asdict()
        disk_io = psutil.disk_io_counters()
        disk_io_stats = disk_io._asdict() if disk_io else {}
        
        # Network stats
        net_io = psutil.net_io_counters()
        net_io_stats = net_io._asdict() if net_io else {}
        
        return {
            "success": True,
            "data": {
                "cpu": {
                    "percent": cpu_percent,
                    "times": cpu_times
                },
                "memory": memory,
                "swap": swap,
                "disk": {
                    "usage": disk_usage,
                    "io": disk_io_stats
                },
                "network": net_io_stats,
                "timestamp": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Failed to get system stats: {e}")
        return {"success": False, "error": str(e)}

@app.get("/system/uptime")
async def get_system_uptime():
    """
    Get system uptime information
    
    Returns:
        System boot time and uptime in various formats
    """
    try:
        boot_time = psutil.boot_time()
        uptime_seconds = time.time() - boot_time
        
        # Convert to readable format
        uptime_days = uptime_seconds // (24 * 3600)
        uptime_hours = (uptime_seconds % (24 * 3600)) // 3600
        uptime_minutes = (uptime_seconds % 3600) // 60
        uptime_seconds_remaining = uptime_seconds % 60
        
        return {
            "success": True,
            "data": {
                "boot_time": datetime.fromtimestamp(boot_time).isoformat(),
                "uptime_seconds": uptime_seconds,
                "uptime_readable": f"{int(uptime_days)} days, {int(uptime_hours)} hours, {int(uptime_minutes)} minutes, {int(uptime_seconds_remaining)} seconds",
                "current_time": datetime.now().isoformat()
            }
        }
    except Exception as e:
        logger.error(f"Failed to get system uptime: {e}")
        return {"success": False, "error": str(e)}

@app.get("/system/environment")
async def get_system_environment():
    """
    Get system environment variables
    
    Returns:
        All system environment variables
    """
    try:
        return {
            "success": True,
            "data": {
                "environment_variables": dict(os.environ),
                "path": os.environ.get('PATH', '').split(os.pathsep)
            }
        }
    except Exception as e:
        logger.error(f"Failed to get environment variables: {e}")
        return {"success": False, "error": str(e)}

@app.get("/system/users")
async def get_system_users():
    """
    Get logged in users information
    
    Returns:
        List of currently logged in users
    """
    try:
        users = []
        for user in psutil.users():
            users.append({
                "name": user.name,
                "terminal": user.terminal,
                "host": user.host,
                "started": datetime.fromtimestamp(user.started).isoformat(),
                "pid": user.pid
            })
        
        return {
            "success": True,
            "data": {
                "users": users,
                "total_users": len(users)
            }
        }
    except Exception as e:
        logger.error(f"Failed to get system users: {e}")
        return {"success": False, "error": str(e)}

@app.get("/system/timezone")
async def get_system_timezone():
    """
    Get system timezone information
    
    Returns:
        Current timezone and offset information
    """
    try:
        import time
        import datetime
        
        # Get timezone info
        tz_offset = time.timezone
        tz_name = time.tzname
        is_dst = time.daylight
        
        current_time = datetime.datetime.now()
        utc_offset = current_time.astimezone().utcoffset()
        
        return {
            "success": True,
            "data": {
                "timezone_names": list(tz_name),
                "timezone_offset_seconds": tz_offset,
                "daylight_saving": bool(is_dst),
                "current_utc_offset": str(utc_offset),
                "current_time_local": current_time.isoformat(),
                "current_time_utc": datetime.datetime.utcnow().isoformat() + "Z"
            }
        }
    except Exception as e:
        logger.error(f"Failed to get timezone info: {e}")
        return {"success": False, "error": str(e)}

@app.post("/system/shutdown")
async def system_shutdown(delay: int = Query(30, description="Delay in seconds before shutdown")):
    """
    Shutdown the system
    
    Args:
        delay: Delay in seconds before shutdown (default: 30)
    
    Returns:
        Confirmation of shutdown command
    """
    try:
        if delay < 0:
            return {"success": False, "error": "Delay cannot be negative"}
        
        # Use Windows shutdown command
        os.system(f"shutdown /s /t {delay}")
        
        return {
            "success": True,
            "data": {
                "message": f"System will shutdown in {delay} seconds",
                "delay_seconds": delay,
                "command": f"shutdown /s /t {delay}"
            }
        }
    except Exception as e:
        logger.error(f"Failed to initiate shutdown: {e}")
        return {"success": False, "error": str(e)}

@app.post("/system/restart")
async def system_restart(delay: int = Query(30, description="Delay in seconds before restart")):
    """
    Restart the system
    
    Args:
        delay: Delay in seconds before restart (default: 30)
    
    Returns:
        Confirmation of restart command
    """
    try:
        if delay < 0:
            return {"success": False, "error": "Delay cannot be negative"}
        
        # Use Windows restart command
        os.system(f"shutdown /r /t {delay}")
        
        return {
            "success": True,
            "data": {
                "message": f"System will restart in {delay} seconds",
                "delay_seconds": delay,
                "command": f"shutdown /r /t {delay}"
            }
        }
    except Exception as e:
        logger.error(f"Failed to initiate restart: {e}")
        return {"success": False, "error": str(e)}

# ============================================================================
# TIER 1: PROCESS MANAGEMENT ENDPOINTS (30 endpoints)
# ============================================================================

@app.get("/process/list")
async def get_process_list():
    """
    List all running processes
    
    Returns:
        List of all running processes with basic information
    """
    try:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'status', 'username']):
            try:
                processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
        
        return {
            "success": True,
            "data": {
                "processes": processes,
                "total_processes": len(processes)
            }
        }
    except Exception as e:
        logger.error(f"Failed to get process list: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/list/detailed")
async def get_detailed_process_list():
    """
    List all processes with detailed information
    
    Returns:
        Detailed information for all running processes
    """
    try:
        processes = []
        for proc in psutil.process_iter(['pid', 'name', 'status', 'username', 'memory_info', 'cpu_percent', 'create_time']):
            try:
                process_info = proc.info
                # Convert create_time to readable format
                if process_info['create_time']:
                    process_info['create_time'] = datetime.fromtimestamp(process_info['create_time']).isoformat()
                processes.append(process_info)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
        
        return {
            "success": True,
            "data": {
                "processes": processes,
                "total_processes": len(processes)
            }
        }
    except Exception as e:
        logger.error(f"Failed to get detailed process list: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/info/{pid}")
async def get_process_info(pid: int):
    """
    Get detailed information for a specific process
    
    Args:
        pid: Process ID
        
    Returns:
        Detailed information for the specified process
    """
    try:
        proc = psutil.Process(pid)
        process_info = proc.as_dict(attrs=[
            'pid', 'name', 'status', 'username', 'memory_info', 'memory_percent',
            'cpu_percent', 'create_time', 'cwd', 'exe', 'cmdline', 'environ',
            'connections', 'num_threads', 'io_counters'
        ])
        
        # Convert timestamps to readable format
        if process_info.get('create_time'):
            process_info['create_time'] = datetime.fromtimestamp(process_info['create_time']).isoformat()
        
        return {
            "success": True,
            "data": process_info
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except Exception as e:
        logger.error(f"Failed to get process info for PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/threads/{pid}")
async def get_process_threads(pid: int):
    """
    Get thread information for a process
    
    Args:
        pid: Process ID
        
    Returns:
        List of threads for the specified process
    """
    try:
        proc = psutil.Process(pid)
        threads = []
        for thread in proc.threads():
            threads.append({
                'id': thread.id,
                'user_time': thread.user_time,
                'system_time': thread.system_time
            })
        
        return {
            "success": True,
            "data": {
                "pid": pid,
                "threads": threads,
                "total_threads": len(threads)
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except Exception as e:
        logger.error(f"Failed to get threads for PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/memory/{pid}")
async def get_process_memory(pid: int):
    """
    Get memory information for a process
    
    Args:
        pid: Process ID
        
    Returns:
        Memory usage information for the specified process
    """
    try:
        proc = psutil.Process(pid)
        memory_info = proc.memory_info()
        memory_percent = proc.memory_percent()
        
        return {
            "success": True,
            "data": {
                "pid": pid,
                "memory_info": {
                    "rss": memory_info.rss,  # Resident Set Size
                    "vms": memory_info.vms,  # Virtual Memory Size
                    "shared": getattr(memory_info, 'shared', 0),
                    "text": getattr(memory_info, 'text', 0),
                    "data": getattr(memory_info, 'data', 0),
                    "lib": getattr(memory_info, 'lib', 0)
                },
                "memory_percent": memory_percent
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except Exception as e:
        logger.error(f"Failed to get memory info for PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/io/{pid}")
async def get_process_io(pid: int):
    """
    Get I/O counters for a process
    
    Args:
        pid: Process ID
        
    Returns:
        I/O statistics for the specified process
    """
    try:
        proc = psutil.Process(pid)
        io_counters = proc.io_counters()
        
        return {
            "success": True,
            "data": {
                "pid": pid,
                "io_counters": {
                    "read_count": io_counters.read_count,
                    "write_count": io_counters.write_count,
                    "read_bytes": io_counters.read_bytes,
                    "write_bytes": io_counters.write_bytes,
                    "other_count": getattr(io_counters, 'other_count', 0),
                    "other_bytes": getattr(io_counters, 'other_bytes', 0)
                }
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except Exception as e:
        logger.error(f"Failed to get I/O info for PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/connections/{pid}")
async def get_process_connections(pid: int):
    """
    Get network connections for a process
    
    Args:
        pid: Process ID
        
    Returns:
        Network connections for the specified process
    """
    try:
        proc = psutil.Process(pid)
        connections = proc.connections()
        
        connection_list = []
        for conn in connections:
            connection_list.append({
                "fd": conn.fd,
                "family": conn.family,
                "type": conn.type,
                "laddr": f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else None,
                "raddr": f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else None,
                "status": conn.status
            })
        
        return {
            "success": True,
            "data": {
                "pid": pid,
                "connections": connection_list,
                "total_connections": len(connection_list)
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except Exception as e:
        logger.error(f"Failed to get connections for PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/environment/{pid}")
async def get_process_environment(pid: int):
    """
    Get environment variables for a process
    
    Args:
        pid: Process ID
        
    Returns:
        Environment variables for the specified process
    """
    try:
        proc = psutil.Process(pid)
        environ = proc.environ()
        
        return {
            "success": True,
            "data": {
                "pid": pid,
                "environment_variables": environ
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except Exception as e:
        logger.error(f"Failed to get environment for PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/children/{pid}")
async def get_process_children(pid: int):
    """
    Get child processes for a process
    
    Args:
        pid: Process ID
        
    Returns:
        Child processes of the specified process
    """
    try:
        proc = psutil.Process(pid)
        children = proc.children(recursive=True)
        
        children_list = []
        for child in children:
            try:
                children_list.append({
                    "pid": child.pid,
                    "name": child.name(),
                    "status": child.status()
                })
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        return {
            "success": True,
            "data": {
                "parent_pid": pid,
                "children": children_list,
                "total_children": len(children_list)
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except Exception as e:
        logger.error(f"Failed to get children for PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/parent/{pid}")
async def get_process_parent(pid: int):
    """
    Get parent process information
    
    Args:
        pid: Process ID
        
    Returns:
        Parent process information
    """
    try:
        proc = psutil.Process(pid)
        parent = proc.parent()
        
        if parent:
            parent_info = {
                "pid": parent.pid,
                "name": parent.name(),
                "status": parent.status()
            }
        else:
            parent_info = None
        
        return {
            "success": True,
            "data": {
                "child_pid": pid,
                "parent": parent_info
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except Exception as e:
        logger.error(f"Failed to get parent for PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/process/kill/{pid}")
async def kill_process(pid: int):
    """
    Kill a process by PID
    
    Args:
        pid: Process ID to kill
        
    Returns:
        Confirmation of process termination
    """
    try:
        proc = psutil.Process(pid)
        proc_name = proc.name()
        proc.kill()
        
        return {
            "success": True,
            "data": {
                "message": f"Process {proc_name} (PID: {pid}) killed successfully",
                "pid": pid,
                "process_name": proc_name
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except psutil.AccessDenied:
        return {"success": False, "error": f"Access denied to kill process with PID {pid}"}
    except Exception as e:
        logger.error(f"Failed to kill process with PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/process/terminate/{pid}")
async def terminate_process(pid: int):
    """
    Terminate a process gracefully
    
    Args:
        pid: Process ID to terminate
        
    Returns:
        Confirmation of process termination
    """
    try:
        proc = psutil.Process(pid)
        proc_name = proc.name()
        proc.terminate()
        
        return {
            "success": True,
            "data": {
                "message": f"Process {proc_name} (PID: {pid}) terminated gracefully",
                "pid": pid,
                "process_name": proc_name
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except psutil.AccessDenied:
        return {"success": False, "error": f"Access denied to terminate process with PID {pid}"}
    except Exception as e:
        logger.error(f"Failed to terminate process with PID {pid}: {e}")
        return {"success": False, "error": str(e)}

# Continue with remaining Tier 1 endpoints
@app.post("/process/suspend/{pid}")
async def suspend_process(pid: int):
    """
    Suspend a process
    
    Args:
        pid: Process ID to suspend
        
    Returns:
        Confirmation of process suspension
    """
    try:
        proc = psutil.Process(pid)
        proc.suspend()
        
        return {
            "success": True,
            "data": {
                "message": f"Process {proc.name()} (PID: {pid}) suspended",
                "pid": pid,
                "process_name": proc.name()
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except psutil.AccessDenied:
        return {"success": False, "error": f"Access denied to suspend process with PID {pid}"}
    except Exception as e:
        logger.error(f"Failed to suspend process with PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/process/resume/{pid}")
async def resume_process(pid: int):
    """
    Resume a suspended process
    
    Args:
        pid: Process ID to resume
        
    Returns:
        Confirmation of process resumption
    """
    try:
        proc = psutil.Process(pid)
        proc.resume()
        
        return {
            "success": True,
            "data": {
                "message": f"Process {proc.name()} (PID: {pid}) resumed",
                "pid": pid,
                "process_name": proc.name()
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except psutil.AccessDenied:
        return {"success": False, "error": f"Access denied to resume process with PID {pid}"}
    except Exception as e:
        logger.error(f"Failed to resume process with PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/process/priority/{pid}")
async def set_process_priority(pid: int, priority: str = Query(..., description="Priority: normal, low, below_normal, above_normal, high, realtime")):
    """
    Set process priority
    
    Args:
        pid: Process ID
        priority: Priority level
        
    Returns:
        Confirmation of priority change
    """
    try:
        proc = psutil.Process(pid)
        
        priority_map = {
            "normal": psutil.NORMAL_PRIORITY_CLASS,
            "low": psutil.IDLE_PRIORITY_CLASS,
            "below_normal": psutil.BELOW_NORMAL_PRIORITY_CLASS,
            "above_normal": psutil.ABOVE_NORMAL_PRIORITY_CLASS,
            "high": psutil.HIGH_PRIORITY_CLASS,
            "realtime": psutil.REALTIME_PRIORITY_CLASS
        }
        
        if priority not in priority_map:
            return {"success": False, "error": f"Invalid priority: {priority}. Must be one of: {list(priority_map.keys())}"}
        
        proc.nice(priority_map[priority])
        
        return {
            "success": True,
            "data": {
                "message": f"Process {proc.name()} (PID: {pid}) priority set to {priority}",
                "pid": pid,
                "process_name": proc.name(),
                "priority": priority
            }
        }
    except psutil.NoSuchProcess:
        return {"success": False, "error": f"Process with PID {pid} not found"}
    except psutil.AccessDenied:
        return {"success": False, "error": f"Access denied to set priority for process with PID {pid}"}
    except Exception as e:
        logger.error(f"Failed to set priority for process with PID {pid}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/process/start")
async def start_process(command: str, working_dir: str = None):
    """
    Start a new process
    
    Args:
        command: Command to execute
        working_dir: Working directory (optional)
        
    Returns:
        Information about the started process
    """
    try:
        import subprocess
        import shlex
        
        # Parse command and arguments
        args = shlex.split(command)
        
        # Start process
        if working_dir:
            proc = subprocess.Popen(args, cwd=working_dir)
        else:
            proc = subprocess.Popen(args)
        
        return {
            "success": True,
            "data": {
                "message": f"Process started with PID: {proc.pid}",
                "pid": proc.pid,
                "command": command,
                "working_dir": working_dir
            }
        }
    except Exception as e:
        logger.error(f"Failed to start process: {e}")
        return {"success": False, "error": str(e)}

@app.get("/process/search")
async def search_processes(name: str = Query(..., description="Process name to search for")):
    """
    Search processes by name
    
    Args:
        name: Process name to search for
        
    Returns:
        List of matching processes
    """
    try:
        matching_processes = []
        for proc in psutil.process_iter(['pid', 'name', 'status', 'username']):
            try:
                if name.lower() in proc.info['name'].lower():
                    matching_processes.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
        
        return {
            "success": True,
            "data": {
                "search_term": name,
                "processes": matching_processes,
                "total_matches": len(matching_processes)
            }
        }
    except Exception as e:
        logger.error(f"Failed to search processes: {e}")
        return {"success": False, "error": str(e)}

# ============================================================================
# TIER 2: FILE SYSTEM ENDPOINTS (40 endpoints)
# ============================================================================

@app.get("/file/read")
async def read_file(path: str = Query(..., description="File path to read")):
    """
    Read file contents
    
    Args:
        path: File path to read
        
    Returns:
        File contents and metadata
    """
    try:
        # Validate path
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        if not os.path.isfile(path):
            return {"success": False, "error": f"Path is not a file: {path}"}
        
        # Read file content
        with open(path, 'r', encoding='utf-8') as file:
            content = file.read()
        
        # Get file metadata
        file_stat = os.stat(path)
        
        return {
            "success": True,
            "data": {
                "path": path,
                "content": content,
                "metadata": {
                    "size": file_stat.st_size,
                    "created": datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
                    "modified": datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
                    "accessed": datetime.fromtimestamp(file_stat.st_atime).isoformat()
                }
            }
        }
    except Exception as e:
        logger.error(f"Failed to read file {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/write")
async def write_file(path: str = Query(..., description="File path to write"), content: str = Query(..., description="Content to write")):
    """
    Write content to file (overwrites existing)
    
    Args:
        path: File path to write
        content: Content to write
        
    Returns:
        Confirmation of file write
    """
    try:
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        # Write file content
        with open(path, 'w', encoding='utf-8') as file:
            file.write(content)
        
        return {
            "success": True,
            "data": {
                "message": f"File written successfully: {path}",
                "path": path,
                "content_length": len(content)
            }
        }
    except Exception as e:
        logger.error(f"Failed to write file {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/append")
async def append_file(path: str = Query(..., description="File path to append to"), content: str = Query(..., description="Content to append")):
    """
    Append content to file
    
    Args:
        path: File path to append to
        content: Content to append
        
    Returns:
        Confirmation of file append
    """
    try:
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        # Append file content
        with open(path, 'a', encoding='utf-8') as file:
            file.write(content)
        
        return {
            "success": True,
            "data": {
                "message": f"Content appended successfully: {path}",
                "path": path,
                "appended_length": len(content)
            }
        }
    except Exception as e:
        logger.error(f"Failed to append to file {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/delete")
async def delete_file(path: str = Query(..., description="File path to delete")):
    """
    Delete a file
    
    Args:
        path: File path to delete
        
    Returns:
        Confirmation of file deletion
    """
    try:
        # Validate path exists and is a file
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        if not os.path.isfile(path):
            return {"success": False, "error": f"Path is not a file: {path}"}
        
        # Delete file
        os.remove(path)
        
        return {
            "success": True,
            "data": {
                "message": f"File deleted successfully: {path}",
                "path": path
            }
        }
    except Exception as e:
        logger.error(f"Failed to delete file {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/copy")
async def copy_file(source: str = Query(..., description="Source file path"), destination: str = Query(..., description="Destination file path")):
    """
    Copy a file
    
    Args:
        source: Source file path
        destination: Destination file path
        
    Returns:
        Confirmation of file copy
    """
    try:
        # Validate source exists and is a file
        if not os.path.exists(source):
            return {"success": False, "error": f"Source file not found: {source}"}
        
        if not os.path.isfile(source):
            return {"success": False, "error": f"Source path is not a file: {source}"}
        
        # Create destination directory if it doesn't exist
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        
        # Copy file
        import shutil
        shutil.copy2(source, destination)
        
        return {
            "success": True,
            "data": {
                "message": f"File copied successfully from {source} to {destination}",
                "source": source,
                "destination": destination
            }
        }
    except Exception as e:
        logger.error(f"Failed to copy file from {source} to {destination}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/move")
async def move_file(source: str = Query(..., description="Source file path"), destination: str = Query(..., description="Destination file path")):
    """
    Move/rename a file
    
    Args:
        source: Source file path
        destination: Destination file path
        
    Returns:
        Confirmation of file move
    """
    try:
        # Validate source exists and is a file
        if not os.path.exists(source):
            return {"success": False, "error": f"Source file not found: {source}"}
        
        if not os.path.isfile(source):
            return {"success": False, "error": f"Source path is not a file: {source}"}
        
        # Create destination directory if it doesn't exist
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        
        # Move file
        import shutil
        shutil.move(source, destination)
        
        return {
            "success": True,
            "data": {
                "message": f"File moved successfully from {source} to {destination}",
                "source": source,
                "destination": destination
            }
        }
    except Exception as e:
        logger.error(f"Failed to move file from {source} to {destination}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/exists")
async def file_exists(path: str = Query(..., description="File path to check")):
    """
    Check if file exists
    
    Args:
        path: File path to check
        
    Returns:
        File existence status and metadata if exists
    """
    try:
        exists = os.path.exists(path)
        is_file = os.path.isfile(path)
        
        result = {
            "exists": exists,
            "is_file": is_file,
            "path": path
        }
        
        if exists and is_file:
            file_stat = os.stat(path)
            result["metadata"] = {
                "size": file_stat.st_size,
                "created": datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
                "accessed": datetime.fromtimestamp(file_stat.st_atime).isoformat()
            }
        
        return {
            "success": True,
            "data": result
        }
    except Exception as e:
        logger.error(f"Failed to check file existence {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/info")
async def get_file_info(path: str = Query(..., description="File path to get info for")):
    """
    Get file metadata (size, dates, etc)
    
    Args:
        path: File path to get info for
        
    Returns:
        File metadata information
    """
    try:
        # Validate path exists and is a file
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        if not os.path.isfile(path):
            return {"success": False, "error": f"Path is not a file: {path}"}
        
        file_stat = os.stat(path)
        
        return {
            "success": True,
            "data": {
                "path": path,
                "size": file_stat.st_size,
                "created": datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
                "accessed": datetime.fromtimestamp(file_stat.st_atime).isoformat(),
                "permissions": oct(file_stat.st_mode)[-3:],
                "inode": file_stat.st_ino,
                "device": file_stat.st_dev
            }
        }
    except Exception as e:
        logger.error(f"Failed to get file info {path}: {e}")
        return {"success": False, "error": str(e)}

# Continue with more File System endpoints
@app.get("/file/hash")
async def get_file_hash(path: str = Query(..., description="File path to hash"), algorithm: str = Query("sha256", description="Hash algorithm: md5, sha1, sha256")):
    """
    Calculate file hash
    
    Args:
        path: File path to hash
        algorithm: Hash algorithm (md5, sha1, sha256)
        
    Returns:
        File hash value
    """
    try:
        import hashlib
        
        # Validate path exists and is a file
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        if not os.path.isfile(path):
            return {"success": False, "error": f"Path is not a file: {path}"}
        
        # Validate algorithm
        valid_algorithms = ['md5', 'sha1', 'sha256']
        if algorithm not in valid_algorithms:
            return {"success": False, "error": f"Invalid algorithm: {algorithm}. Must be one of: {valid_algorithms}"}
        
        # Calculate hash
        hash_obj = hashlib.new(algorithm)
        with open(path, 'rb') as file:
            for chunk in iter(lambda: file.read(4096), b""):
                hash_obj.update(chunk)
        
        return {
            "success": True,
            "data": {
                "path": path,
                "algorithm": algorithm,
                "hash": hash_obj.hexdigest()
            }
        }
    except Exception as e:
        logger.error(f"Failed to calculate file hash for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/permissions")
async def get_file_permissions(path: str = Query(..., description="File path to get permissions for")):
    """
    Get file permissions
    
    Args:
        path: File path to get permissions for
        
    Returns:
        File permissions information
    """
    try:
        # Validate path exists
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        file_stat = os.stat(path)
        
        return {
            "success": True,
            "data": {
                "path": path,
                "permissions": oct(file_stat.st_mode)[-3:],
                "readable": os.access(path, os.R_OK),
                "writable": os.access(path, os.W_OK),
                "executable": os.access(path, os.X_OK)
            }
        }
    except Exception as e:
        logger.error(f"Failed to get file permissions for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/directory/create")
async def create_directory(path: str = Query(..., description="Directory path to create")):
    """
    Create directory
    
    Args:
        path: Directory path to create
        
    Returns:
        Confirmation of directory creation
    """
    try:
        # Create directory (with parents if needed)
        os.makedirs(path, exist_ok=True)
        
        return {
            "success": True,
            "data": {
                "message": f"Directory created successfully: {path}",
                "path": path
            }
        }
    except Exception as e:
        logger.error(f"Failed to create directory {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/directory/delete")
async def delete_directory(path: str = Query(..., description="Directory path to delete"), recursive: bool = Query(False, description="Delete recursively")):
    """
    Delete directory
    
    Args:
        path: Directory path to delete
        recursive: Delete recursively (default: False)
        
    Returns:
        Confirmation of directory deletion
    """
    try:
        # Validate path exists and is a directory
        if not os.path.exists(path):
            return {"success": False, "error": f"Directory not found: {path}"}
        
        if not os.path.isdir(path):
            return {"success": False, "error": f"Path is not a directory: {path}"}
        
        # Delete directory
        if recursive:
            import shutil
            shutil.rmtree(path)
        else:
            os.rmdir(path)
        
        return {
            "success": True,
            "data": {
                "message": f"Directory deleted successfully: {path}",
                "path": path,
                "recursive": recursive
            }
        }
    except Exception as e:
        logger.error(f"Failed to delete directory {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/directory/list")
async def list_directory(path: str = Query(..., description="Directory path to list")):
    """
    List directory contents
    
    Args:
        path: Directory path to list
        
    Returns:
        Directory contents
    """
    try:
        # Validate path exists and is a directory
        if not os.path.exists(path):
            return {"success": False, "error": f"Directory not found: {path}"}
        
        if not os.path.isdir(path):
            return {"success": False, "error": f"Path is not a directory: {path}"}
        
        # List directory contents
        items = []
        for item in os.listdir(path):
            item_path = os.path.join(path, item)
            item_stat = os.stat(item_path)
            
            items.append({
                "name": item,
                "path": item_path,
                "is_file": os.path.isfile(item_path),
                "is_directory": os.path.isdir(item_path),
                "size": item_stat.st_size if os.path.isfile(item_path) else 0,
                "modified": datetime.fromtimestamp(item_stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(item_stat.st_ctime).isoformat()
            })
        
        return {
            "success": True,
            "data": {
                "path": path,
                "items": items,
                "total_items": len(items)
            }
        }
    except Exception as e:
        logger.error(f"Failed to list directory {path}: {e}")
        return {"success": False, "error": str(e)}

# Continue with remaining Tier 2 File System endpoints
@app.get("/file/search")
async def search_files(path: str = Query(..., description="Directory path to search"), pattern: str = Query(..., description="Search pattern (glob)"), recursive: bool = Query(True, description="Search recursively")):
    """
    Search for files matching pattern
    
    Args:
        path: Directory path to search
        pattern: Search pattern (glob)
        recursive: Search recursively (default: True)
        
    Returns:
        List of matching files
    """
    try:
        import glob
        
        # Validate path exists and is a directory
        if not os.path.exists(path):
            return {"success": False, "error": f"Directory not found: {path}"}
        
        if not os.path.isdir(path):
            return {"success": False, "error": f"Path is not a directory: {path}"}
        
        # Build search pattern
        search_path = os.path.join(path, "**", pattern) if recursive else os.path.join(path, pattern)
        
        # Find matching files
        matching_files = []
        for file_path in glob.glob(search_path, recursive=recursive):
            if os.path.isfile(file_path):
                file_stat = os.stat(file_path)
                matching_files.append({
                    "path": file_path,
                    "size": file_stat.st_size,
                    "modified": datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
                    "created": datetime.fromtimestamp(file_stat.st_ctime).isoformat()
                })
        
        return {
            "success": True,
            "data": {
                "search_path": path,
                "pattern": pattern,
                "recursive": recursive,
                "files": matching_files,
                "total_matches": len(matching_files)
            }
        }
    except Exception as e:
        logger.error(f"Failed to search files in {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/duplicates")
async def find_duplicate_files(path: str = Query(..., description="Directory path to scan"), algorithm: str = Query("sha256", description="Hash algorithm: md5, sha1, sha256")):
    """
    Find duplicate files by hash
    
    Args:
        path: Directory path to scan
        algorithm: Hash algorithm (md5, sha1, sha256)
        
    Returns:
        List of duplicate file groups
    """
    try:
        import hashlib
        from collections import defaultdict
        
        # Validate path exists and is a directory
        if not os.path.exists(path):
            return {"success": False, "error": f"Directory not found: {path}"}
        
        if not os.path.isdir(path):
            return {"success": False, "error": f"Path is not a directory: {path}"}
        
        # Validate algorithm
        valid_algorithms = ['md5', 'sha1', 'sha256']
        if algorithm not in valid_algorithms:
            return {"success": False, "error": f"Invalid algorithm: {algorithm}. Must be one of: {valid_algorithms}"}
        
        # Build file hash dictionary
        hash_dict = defaultdict(list)
        
        for root, dirs, files in os.walk(path):
            for file in files:
                file_path = os.path.join(root, file)
                try:
                    # Calculate file hash
                    hash_obj = hashlib.new(algorithm)
                    with open(file_path, 'rb') as f:
                        for chunk in iter(lambda: f.read(4096), b""):
                            hash_obj.update(chunk)
                    
                    file_hash = hash_obj.hexdigest()
                    file_stat = os.stat(file_path)
                    
                    hash_dict[file_hash].append({
                        "path": file_path,
                        "size": file_stat.st_size,
                        "modified": datetime.fromtimestamp(file_stat.st_mtime).isoformat()
                    })
                except (OSError, IOError):
                    continue
        
        # Find duplicates (files with same hash)
        duplicates = []
        for file_hash, files in hash_dict.items():
            if len(files) > 1:
                duplicates.append({
                    "hash": file_hash,
                    "files": files,
                    "count": len(files)
                })
        
        return {
            "success": True,
            "data": {
                "scan_path": path,
                "algorithm": algorithm,
                "total_files_scanned": sum(len(files) for files in hash_dict.values()),
                "unique_files": len(hash_dict),
                "duplicate_groups": duplicates,
                "total_duplicates": len(duplicates)
            }
        }
    except Exception as e:
        logger.error(f"Failed to find duplicate files in {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/compress")
async def compress_file(source: str = Query(..., description="Source file path"), destination: str = Query(..., description="Destination archive path")):
    """
    Compress a file using gzip
    
    Args:
        source: Source file path
        destination: Destination archive path
        
    Returns:
        Confirmation of file compression
    """
    try:
        import gzip
        
        # Validate source exists and is a file
        if not os.path.exists(source):
            return {"success": False, "error": f"Source file not found: {source}"}
        
        if not os.path.isfile(source):
            return {"success": False, "error": f"Source path is not a file: {source}"}
        
        # Create destination directory if it doesn't exist
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        
        # Compress file
        with open(source, 'rb') as f_in:
            with gzip.open(destination, 'wb') as f_out:
                f_out.writelines(f_in)
        
        original_size = os.path.getsize(source)
        compressed_size = os.path.getsize(destination)
        compression_ratio = (1 - compressed_size / original_size) * 100
        
        return {
            "success": True,
            "data": {
                "message": f"File compressed successfully: {source} -> {destination}",
                "source": source,
                "destination": destination,
                "original_size": original_size,
                "compressed_size": compressed_size,
                "compression_ratio": round(compression_ratio, 2)
            }
        }
    except Exception as e:
        logger.error(f"Failed to compress file {source}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/decompress")
async def decompress_file(source: str = Query(..., description="Source archive path"), destination: str = Query(..., description="Destination file path")):
    """
    Decompress a gzip file
    
    Args:
        source: Source archive path
        destination: Destination file path
        
    Returns:
        Confirmation of file decompression
    """
    try:
        import gzip
        
        # Validate source exists and is a file
        if not os.path.exists(source):
            return {"success": False, "error": f"Source file not found: {source}"}
        
        if not os.path.isfile(source):
            return {"success": False, "error": f"Source path is not a file: {source}"}
        
        # Create destination directory if it doesn't exist
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        
        # Decompress file
        with gzip.open(source, 'rb') as f_in:
            with open(destination, 'wb') as f_out:
                f_out.writelines(f_in)
        
        compressed_size = os.path.getsize(source)
        decompressed_size = os.path.getsize(destination)
        
        return {
            "success": True,
            "data": {
                "message": f"File decompressed successfully: {source} -> {destination}",
                "source": source,
                "destination": destination,
                "compressed_size": compressed_size,
                "decompressed_size": decompressed_size
            }
        }
    except Exception as e:
        logger.error(f"Failed to decompress file {source}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/encrypt")
async def encrypt_file(path: str = Query(..., description="File path to encrypt"), password: str = Query(..., description="Encryption password")):
    """
    Encrypt a file using simple XOR encryption (for demonstration)
    
    Args:
        path: File path to encrypt
        password: Encryption password
        
    Returns:
        Confirmation of file encryption
    """
    try:
        from cryptography.fernet import Fernet
        import base64
        
        # Validate path exists and is a file
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        if not os.path.isfile(path):
            return {"success": False, "error": f"Path is not a file: {path}"}
        
        # Generate key from password
        key = base64.urlsafe_b64encode(password.ljust(32)[:32].encode())
        fernet = Fernet(key)
        
        # Read and encrypt file
        with open(path, 'rb') as file:
            original_data = file.read()
        
        encrypted_data = fernet.encrypt(original_data)
        
        # Write encrypted file
        encrypted_path = path + '.encrypted'
        with open(encrypted_path, 'wb') as file:
            file.write(encrypted_data)
        
        return {
            "success": True,
            "data": {
                "message": f"File encrypted successfully: {path} -> {encrypted_path}",
                "original_path": path,
                "encrypted_path": encrypted_path,
                "original_size": len(original_data),
                "encrypted_size": len(encrypted_data)
            }
        }
    except Exception as e:
        logger.error(f"Failed to encrypt file {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/decrypt")
async def decrypt_file(path: str = Query(..., description="Encrypted file path"), password: str = Query(..., description="Decryption password"), output_path: str = Query(..., description="Output file path")):
    """
    Decrypt a file
    
    Args:
        path: Encrypted file path
        password: Decryption password
        output_path: Output file path
        
    Returns:
        Confirmation of file decryption
    """
    try:
        from cryptography.fernet import Fernet
        import base64
        
        # Validate path exists and is a file
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        if not os.path.isfile(path):
            return {"success": False, "error": f"Path is not a file: {path}"}
        
        # Generate key from password
        key = base64.urlsafe_b64encode(password.ljust(32)[:32].encode())
        fernet = Fernet(key)
        
        # Read and decrypt file
        with open(path, 'rb') as file:
            encrypted_data = file.read()
        
        try:
            decrypted_data = fernet.decrypt(encrypted_data)
        except Exception:
            return {"success": False, "error": "Invalid password or corrupted file"}
        
        # Write decrypted file
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, 'wb') as file:
            file.write(decrypted_data)
        
        return {
            "success": True,
            "data": {
                "message": f"File decrypted successfully: {path} -> {output_path}",
                "encrypted_path": path,
                "decrypted_path": output_path,
                "encrypted_size": len(encrypted_data),
                "decrypted_size": len(decrypted_data)
            }
        }
    except Exception as e:
        logger.error(f"Failed to decrypt file {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/path/info")
async def get_path_info(path: str = Query(..., description="Path to analyze")):
    """
    Get comprehensive path information
    
    Args:
        path: Path to analyze
        
    Returns:
        Detailed path information
    """
    try:
        if not os.path.exists(path):
            return {"success": False, "error": f"Path not found: {path}"}
        
        path_info = {
            "path": path,
            "exists": True,
            "is_file": os.path.isfile(path),
            "is_directory": os.path.isdir(path),
            "is_link": os.path.islink(path),
            "absolute_path": os.path.abspath(path),
            "real_path": os.path.realpath(path),
            "parent_directory": os.path.dirname(path),
            "filename": os.path.basename(path) if os.path.isfile(path) else None,
            "directory_name": os.path.basename(path) if os.path.isdir(path) else None
        }
        
        # Add file/directory specific info
        if os.path.isfile(path):
            file_stat = os.stat(path)
            path_info.update({
                "size": file_stat.st_size,
                "created": datetime.fromtimestamp(file_stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(file_stat.st_mtime).isoformat(),
                "accessed": datetime.fromtimestamp(file_stat.st_atime).isoformat(),
                "extension": os.path.splitext(path)[1]
            })
        elif os.path.isdir(path):
            dir_stat = os.stat(path)
            path_info.update({
                "created": datetime.fromtimestamp(dir_stat.st_ctime).isoformat(),
                "modified": datetime.fromtimestamp(dir_stat.st_mtime).isoformat(),
                "accessed": datetime.fromtimestamp(dir_stat.st_atime).isoformat()
            })
        
        return {
            "success": True,
            "data": path_info
        }
    except Exception as e:
        logger.error(f"Failed to get path info for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/path/normalize")
async def normalize_path(path: str = Query(..., description="Path to normalize")):
    """
    Normalize a file path
    
    Args:
        path: Path to normalize
        
    Returns:
        Normalized path information
    """
    try:
        normalized = os.path.normpath(path)
        absolute = os.path.abspath(path)
        real = os.path.realpath(path) if os.path.exists(path) else None
        
        return {
            "success": True,
            "data": {
                "original_path": path,
                "normalized_path": normalized,
                "absolute_path": absolute,
                "real_path": real,
                "exists": os.path.exists(path)
            }
        }
    except Exception as e:
        logger.error(f"Failed to normalize path {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/path/join")
async def join_paths(parts: List[str] = Query(..., description="Path parts to join")):
    """
    Join multiple path parts
    
    Args:
        parts: List of path parts to join
        
    Returns:
        Joined path
    """
    try:
        joined_path = os.path.join(*parts)
        
        return {
            "success": True,
            "data": {
                "parts": parts,
                "joined_path": joined_path,
                "normalized_path": os.path.normpath(joined_path),
                "absolute_path": os.path.abspath(joined_path)
            }
        }
    except Exception as e:
        logger.error(f"Failed to join paths {parts}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/path/split")
async def split_path(path: str = Query(..., description="Path to split")):
    """
    Split a file path into components
    
    Args:
        path: Path to split
        
    Returns:
        Path components
    """
    try:
        dirname = os.path.dirname(path)
        basename = os.path.basename(path)
        name, extension = os.path.splitext(basename)
        
        return {
            "success": True,
            "data": {
                "original_path": path,
                "directory": dirname,
                "basename": basename,
                "filename": name,
                "extension": extension,
                "components": path.split(os.sep)
            }
        }
    except Exception as e:
        logger.error(f"Failed to split path {path}: {e}")
        return {"success": False, "error": str(e)}

# Continue with remaining Tier 2 File System endpoints
@app.get("/file/compare")
async def compare_files(file1: str = Query(..., description="First file path"), file2: str = Query(..., description="Second file path")):
    """
    Compare two files for equality
    
    Args:
        file1: First file path
        file2: Second file path
        
    Returns:
        Comparison results
    """
    try:
        # Validate files exist
        if not os.path.exists(file1):
            return {"success": False, "error": f"File not found: {file1}"}
        if not os.path.exists(file2):
            return {"success": False, "error": f"File not found: {file2}"}
        
        if not os.path.isfile(file1):
            return {"success": False, "error": f"Path is not a file: {file1}"}
        if not os.path.isfile(file2):
            return {"success": False, "error": f"Path is not a file: {file2}"}
        
        # Compare file sizes first
        size1 = os.path.getsize(file1)
        size2 = os.path.getsize(file2)
        size_equal = size1 == size2
        
        # Compare modification times
        mtime1 = os.path.getmtime(file1)
        mtime2 = os.path.getmtime(file2)
        mtime_equal = mtime1 == mtime2
        
        # Compare content if sizes are equal
        content_equal = False
        if size_equal:
            import hashlib
            hash1 = hashlib.md5(open(file1, 'rb').read()).hexdigest()
            hash2 = hashlib.md5(open(file2, 'rb').read()).hexdigest()
            content_equal = hash1 == hash2
        
        return {
            "success": True,
            "data": {
                "file1": file1,
                "file2": file2,
                "size_equal": size_equal,
                "size1": size1,
                "size2": size2,
                "mtime_equal": mtime_equal,
                "mtime1": datetime.fromtimestamp(mtime1).isoformat(),
                "mtime2": datetime.fromtimestamp(mtime2).isoformat(),
                "content_equal": content_equal,
                "files_identical": size_equal and content_equal
            }
        }
    except Exception as e:
        logger.error(f"Failed to compare files {file1} and {file2}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/lock/status")
async def get_file_lock_status(path: str = Query(..., description="File path to check lock status")):
    """
    Check if a file is locked by another process
    
    Args:
        path: File path to check
        
    Returns:
        File lock status information
    """
    try:
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        if not os.path.isfile(path):
            return {"success": False, "error": f"Path is not a file: {path}"}
        
        # Try to open file in exclusive mode to check if locked
        try:
            with open(path, 'a') as f:
                locked = False
        except IOError:
            locked = True
        
        # Check which processes might be using the file
        processes_using_file = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                for file in proc.open_files():
                    if file.path.lower() == os.path.abspath(path).lower():
                        processes_using_file.append({
                            "pid": proc.pid,
                            "name": proc.name(),
                            "path": file.path
                        })
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        
        return {
            "success": True,
            "data": {
                "path": path,
                "locked": locked,
                "processes_using_file": processes_using_file,
                "total_processes": len(processes_using_file)
            }
        }
    except Exception as e:
        logger.error(f"Failed to check file lock status for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/attributes/set")
async def set_file_attributes(path: str = Query(..., description="File path"), attributes: List[str] = Query(..., description="Attributes to set: readonly, hidden, system, archive")):
    """
    Set file attributes
    
    Args:
        path: File path
        attributes: List of attributes to set
        
    Returns:
        Confirmation of attribute changes
    """
    try:
        import win32api
        import win32con
        
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        # Get current attributes
        current_attrs = win32api.GetFileAttributes(path)
        
        # Map attribute names to Windows constants
        attr_map = {
            "readonly": win32con.FILE_ATTRIBUTE_READONLY,
            "hidden": win32con.FILE_ATTRIBUTE_HIDDEN,
            "system": win32con.FILE_ATTRIBUTE_SYSTEM,
            "archive": win32con.FILE_ATTRIBUTE_ARCHIVE
        }
        
        # Set new attributes
        new_attrs = current_attrs
        for attr in attributes:
            if attr in attr_map:
                new_attrs |= attr_map[attr]
            else:
                return {"success": False, "error": f"Invalid attribute: {attr}. Must be one of: {list(attr_map.keys())}"}
        
        win32api.SetFileAttributes(path, new_attrs)
        
        return {
            "success": True,
            "data": {
                "path": path,
                "attributes_set": attributes,
                "previous_attributes": current_attrs,
                "new_attributes": new_attrs
            }
        }
    except Exception as e:
        logger.error(f"Failed to set file attributes for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/file/attributes/get")
async def get_file_attributes(path: str = Query(..., description="File path")):
    """
    Get file attributes
    
    Args:
        path: File path
        
    Returns:
        File attributes information
    """
    try:
        import win32api
        import win32con
        
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        attrs = win32api.GetFileAttributes(path)
        
        # Decode attributes
        attribute_info = {
            "readonly": bool(attrs & win32con.FILE_ATTRIBUTE_READONLY),
            "hidden": bool(attrs & win32con.FILE_ATTRIBUTE_HIDDEN),
            "system": bool(attrs & win32con.FILE_ATTRIBUTE_SYSTEM),
            "archive": bool(attrs & win32con.FILE_ATTRIBUTE_ARCHIVE),
            "directory": bool(attrs & win32con.FILE_ATTRIBUTE_DIRECTORY),
            "compressed": bool(attrs & win32con.FILE_ATTRIBUTE_COMPRESSED),
            "encrypted": bool(attrs & win32con.FILE_ATTRIBUTE_ENCRYPTED),
            "temporary": bool(attrs & win32con.FILE_ATTRIBUTE_TEMPORARY),
            "raw_value": attrs
        }
        
        return {
            "success": True,
            "data": {
                "path": path,
                "attributes": attribute_info
            }
        }
    except Exception as e:
        logger.error(f"Failed to get file attributes for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/file/timestamps/set")
async def set_file_timestamps(path: str = Query(..., description="File path"), 
                             created: str = Query(None, description="Creation time (ISO format)"),
                             modified: str = Query(None, description="Modified time (ISO format)"),
                             accessed: str = Query(None, description="Accessed time (ISO format)")):
    """
    Set file timestamps
    
    Args:
        path: File path
        created: Creation time (ISO format)
        modified: Modified time (ISO format)
        accessed: Accessed time (ISO format)
        
    Returns:
        Confirmation of timestamp changes
    """
    try:
        import win32file
        import pywintypes
        
        if not os.path.exists(path):
            return {"success": False, "error": f"File not found: {path}"}
        
        # Get current timestamps
        handle = win32file.CreateFile(
            path,
            win32file.GENERIC_WRITE,
            win32file.FILE_SHARE_READ | win32file.FILE_SHARE_WRITE,
            None,
            win32file.OPEN_EXISTING,
            0,
            None
        )
        
        current_times = win32file.GetFileTime(handle)
        
        # Convert string times to Windows FILETIME
        new_times = list(current_times)
        
        if created:
            dt = datetime.fromisoformat(created.replace('Z', '+00:00'))
            new_times[0] = pywintypes.Time(dt.timestamp())
        
        if modified:
            dt = datetime.fromisoformat(modified.replace('Z', '+00:00'))
            new_times[1] = pywintypes.Time(dt.timestamp())
        
        if accessed:
            dt = datetime.fromisoformat(accessed.replace('Z', '+00:00'))
            new_times[2] = pywintypes.Time(dt.timestamp())
        
        # Set new timestamps
        win32file.SetFileTime(handle, *new_times)
        win32file.CloseHandle(handle)
        
        return {
            "success": True,
            "data": {
                "path": path,
                "timestamps_set": {
                    "created": created,
                    "modified": modified,
                    "accessed": accessed
                }
            }
        }
    except Exception as e:
        logger.error(f"Failed to set file timestamps for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/directory/copy")
async def copy_directory(source: str = Query(..., description="Source directory path"), destination: str = Query(..., description="Destination directory path")):
    """
    Copy directory recursively
    
    Args:
        source: Source directory path
        destination: Destination directory path
        
    Returns:
        Confirmation of directory copy
    """
    try:
        import shutil
        
        # Validate source exists and is a directory
        if not os.path.exists(source):
            return {"success": False, "error": f"Source directory not found: {source}"}
        
        if not os.path.isdir(source):
            return {"success": False, "error": f"Source path is not a directory: {source}"}
        
        # Copy directory
        shutil.copytree(source, destination)
        
        return {
            "success": True,
            "data": {
                "message": f"Directory copied successfully from {source} to {destination}",
                "source": source,
                "destination": destination
            }
        }
    except Exception as e:
        logger.error(f"Failed to copy directory from {source} to {destination}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/directory/move")
async def move_directory(source: str = Query(..., description="Source directory path"), destination: str = Query(..., description="Destination directory path")):
    """
    Move/rename directory
    
    Args:
        source: Source directory path
        destination: Destination directory path
        
    Returns:
        Confirmation of directory move
    """
    try:
        import shutil
        
        # Validate source exists and is a directory
        if not os.path.exists(source):
            return {"success": False, "error": f"Source directory not found: {source}"}
        
        if not os.path.isdir(source):
            return {"success": False, "error": f"Source path is not a directory: {source}"}
        
        # Move directory
        shutil.move(source, destination)
        
        return {
            "success": True,
            "data": {
                "message": f"Directory moved successfully from {source} to {destination}",
                "source": source,
                "destination": destination
            }
        }
    except Exception as e:
        logger.error(f"Failed to move directory from {source} to {destination}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/directory/size")
async def get_directory_size(path: str = Query(..., description="Directory path")):
    """
    Calculate directory size recursively
    
    Args:
        path: Directory path
        
    Returns:
        Directory size information
    """
    try:
        # Validate path exists and is a directory
        if not os.path.exists(path):
            return {"success": False, "error": f"Directory not found: {path}"}
        
        if not os.path.isdir(path):
            return {"success": False, "error": f"Path is not a directory: {path}"}
        
        total_size = 0
        file_count = 0
        dir_count = 0
        
        for dirpath, dirnames, filenames in os.walk(path):
            dir_count += len(dirnames)
            for filename in filenames:
                filepath = os.path.join(dirpath, filename)
                try:
                    total_size += os.path.getsize(filepath)
                    file_count += 1
                except OSError:
                    continue
        
        return {
            "success": True,
            "data": {
                "path": path,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "total_size_gb": round(total_size / (1024 * 1024 * 1024), 2),
                "file_count": file_count,
                "directory_count": dir_count,
                "total_items": file_count + dir_count
            }
        }
    except Exception as e:
        logger.error(f"Failed to calculate directory size for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/directory/tree")
async def get_directory_tree(path: str = Query(..., description="Directory path"), max_depth: int = Query(3, description="Maximum depth to traverse")):
    """
    Get directory tree structure
    
    Args:
        path: Directory path
        max_depth: Maximum depth to traverse
        
    Returns:
        Directory tree structure
    """
    try:
        # Validate path exists and is a directory
        if not os.path.exists(path):
            return {"success": False, "error": f"Directory not found: {path}"}
        
        if not os.path.isdir(path):
            return {"success": False, "error": f"Path is not a directory: {path}"}
        
        def build_tree(current_path, current_depth=0):
            if current_depth > max_depth:
                return None
            
            tree = {
                "name": os.path.basename(current_path),
                "path": current_path,
                "type": "directory",
                "size": 0,
                "children": []
            }
            
            try:
                for item in os.listdir(current_path):
                    item_path = os.path.join(current_path, item)
                    if os.path.isdir(item_path):
                        child_tree = build_tree(item_path, current_depth + 1)
                        if child_tree:
                            tree["children"].append(child_tree)
                    else:
                        try:
                            size = os.path.getsize(item_path)
                            tree["children"].append({
                                "name": item,
                                "path": item_path,
                                "type": "file",
                                "size": size,
                                "modified": datetime.fromtimestamp(os.path.getmtime(item_path)).isoformat()
                            })
                            tree["size"] += size
                        except OSError:
                            continue
                
                # Calculate total size including subdirectories
                for child in tree["children"]:
                    if child["type"] == "directory":
                        tree["size"] += child.get("size", 0)
            
            except (OSError, PermissionError):
                pass
            
            return tree
        
        tree = build_tree(path)
        
        return {
            "success": True,
            "data": {
                "path": path,
                "max_depth": max_depth,
                "tree": tree
            }
        }
    except Exception as e:
        logger.error(f"Failed to get directory tree for {path}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/temp/file/create")
async def create_temp_file(prefix: str = Query("tmp", description="File prefix"), suffix: str = Query(".tmp", description="File suffix")):
    """
    Create a temporary file
    
    Args:
        prefix: File prefix
        suffix: File suffix
        
    Returns:
        Information about created temporary file
    """
    try:
        import tempfile
        
        # Create temporary file
        fd, temp_path = tempfile.mkstemp(prefix=prefix, suffix=suffix)
        
        # Close the file descriptor
        os.close(fd)
        
        return {
            "success": True,
            "data": {
                "message": f"Temporary file created: {temp_path}",
                "path": temp_path,
                "prefix": prefix,
                "suffix": suffix
            }
        }
    except Exception as e:
        logger.error(f"Failed to create temporary file: {e}")
        return {"success": False, "error": str(e)}

@app.get("/temp/directory/create")
async def create_temp_directory(prefix: str = Query("tmp", description="Directory prefix")):
    """
    Create a temporary directory
    
    Args:
        prefix: Directory prefix
        
    Returns:
        Information about created temporary directory
    """
    try:
        import tempfile
        
        # Create temporary directory
        temp_path = tempfile.mkdtemp(prefix=prefix)
        
        return {
            "success": True,
            "data": {
                "message": f"Temporary directory created: {temp_path}",
                "path": temp_path,
                "prefix": prefix
            }
        }
    except Exception as e:
        logger.error(f"Failed to create temporary directory: {e}")
        return {"success": False, "error": str(e)}

@app.get("/filesystem/stats")
async def get_filesystem_stats(path: str = Query("/", description="Path to check filesystem")):
    """
    Get filesystem statistics
    
    Args:
        path: Path to check filesystem
        
    Returns:
        Filesystem statistics
    """
    try:
        # Get disk usage statistics
        disk_usage = psutil.disk_usage(path)
        
        # Get disk I/O statistics
        disk_io = psutil.disk_io_counters()
        
        # Get partition information
        partitions = []
        for partition in psutil.disk_partitions():
            try:
                partition_usage = psutil.disk_usage(partition.mountpoint)
                partitions.append({
                    "device": partition.device,
                    "mountpoint": partition.mountpoint,
                    "fstype": partition.fstype,
                    "opts": partition.opts,
                    "total": partition_usage.total,
                    "used": partition_usage.used,
                    "free": partition_usage.free,
                    "percent": partition_usage.percent
                })
            except (OSError, PermissionError):
                continue
        
        return {
            "success": True,
            "data": {
                "path": path,
                "disk_usage": {
                    "total": disk_usage.total,
                    "used": disk_usage.used,
                    "free": disk_usage.free,
                    "percent": disk_usage.percent
                },
                "disk_io": disk_io._asdict() if disk_io else {},
                "partitions": partitions,
                "total_partitions": len(partitions)
            }
        }
    except Exception as e:
        logger.error(f"Failed to get filesystem stats for {path}: {e}")
        return {"success": False, "error": str(e)}

# ============================================================================
# TIER 3: REGISTRY OPERATIONS ENDPOINTS (30 endpoints)
# ============================================================================

@app.get("/registry/keys")
async def list_registry_keys(hive: str = Query("HKEY_CURRENT_USER", description="Registry hive")):
    """
    List registry keys in a hive
    
    Args:
        hive: Registry hive (HKEY_CURRENT_USER, HKEY_LOCAL_MACHINE, etc.)
        
    Returns:
        List of registry keys
    """
    try:
        # Map hive names to winreg constants
        hive_map = {
            "HKEY_CLASSES_ROOT": winreg.HKEY_CLASSES_ROOT,
            "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
            "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
            "HKEY_USERS": winreg.HKEY_USERS,
            "HKEY_CURRENT_CONFIG": winreg.HKEY_CURRENT_CONFIG
        }
        
        if hive not in hive_map:
            return {"success": False, "error": f"Invalid hive: {hive}. Must be one of: {list(hive_map.keys())}"}
        
        # Open registry key
        key = winreg.OpenKey(hive_map[hive], "")
        
        keys = []
        index = 0
        while True:
            try:
                subkey = winreg.EnumKey(key, index)
                keys.append(subkey)
                index += 1
            except WindowsError:
                break
        
        winreg.CloseKey(key)
        
        return {
            "success": True,
            "data": {
                "hive": hive,
                "keys": keys,
                "total_keys": len(keys)
            }
        }
    except Exception as e:
        logger.error(f"Failed to list registry keys for hive {hive}: {e}")
        return {"success": False, "error": str(e)}

@app.get("/registry/values")
async def list_registry_values(hive: str = Query("HKEY_CURRENT_USER", description="Registry hive"), key_path: str = Query("", description="Registry key path")):
    """
    List registry values in a key
    
    Args:
        hive: Registry hive
        key_path: Registry key path
        
    Returns:
        List of registry values
    """
    try:
        # Map hive names to winreg constants
        hive_map = {
            "HKEY_CLASSES_ROOT": winreg.HKEY_CLASSES_ROOT,
            "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
            "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
            "HKEY_USERS": winreg.HKEY_USERS,
            "HKEY_CURRENT_CONFIG": winreg.HKEY_CURRENT_CONFIG
        }
        
        if hive not in hive_map:
            return {"success": False, "error": f"Invalid hive: {hive}. Must be one of: {list(hive_map.keys())}"}
        
        # Open registry key
        key = winreg.OpenKey(hive_map[hive], key_path)
        
        values = []
        index = 0
        while True:
            try:
                name, value, value_type = winreg.EnumValue(key, index)
                
                # Convert value type to string
                type_map = {
                    winreg.REG_BINARY: "REG_BINARY",
                    winreg.REG_DWORD: "REG_DWORD",
                    winreg.REG_DWORD_LITTLE_ENDIAN: "REG_DWORD_LITTLE_ENDIAN",
                    winreg.REG_DWORD_BIG_ENDIAN: "REG_DWORD_BIG_ENDIAN",
                    winreg.REG_EXPAND_SZ: "REG_EXPAND_SZ",
                    winreg.REG_LINK: "REG_LINK",
                    winreg.REG_MULTI_SZ: "REG_MULTI_SZ",
                    winreg.REG_NONE: "REG_NONE",
                    winreg.REG_QWORD: "REG_QWORD",
                    winreg.REG_QWORD_LITTLE_ENDIAN: "REG_QWORD_LITTLE_ENDIAN",
                    winreg.REG_SZ: "REG_SZ"
                }
                
                value_type_str = type_map.get(value_type, f"UNKNOWN({value_type})")
                
                values.append({
                    "name": name,
                    "value": str(value) if not isinstance(value, bytes) else value.hex(),
                    "type": value_type_str,
                    "raw_type": value_type
                })
                index += 1
            except WindowsError:
                break
        
        winreg.CloseKey(key)
        
        return {
            "success": True,
            "data": {
                "hive": hive,
                "key_path": key_path,
                "values": values,
                "total_values": len(values)
            }
        }
    except Exception as e:
        logger.error(f"Failed to list registry values for {hive}\\{key_path}: {e}")
        return {"success": False, "error": str(e)}

# Continue with Tier 3 Registry Operations endpoints
@app.get("/registry/read")
async def read_registry_value(hive: str = Query("HKEY_CURRENT_USER", description="Registry hive"), key_path: str = Query(..., description="Registry key path"), value_name: str = Query(..., description="Value name")):
    """
    Read a registry value
    
    Args:
        hive: Registry hive
        key_path: Registry key path
        value_name: Value name
        
    Returns:
        Registry value data
    """
    try:
        # Map hive names to winreg constants
        hive_map = {
            "HKEY_CLASSES_ROOT": winreg.HKEY_CLASSES_ROOT,
            "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
            "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
            "HKEY_USERS": winreg.HKEY_USERS,
            "HKEY_CURRENT_CONFIG": winreg.HKEY_CURRENT_CONFIG
        }
        
        if hive not in hive_map:
            return {"success": False, "error": f"Invalid hive: {hive}. Must be one of: {list(hive_map.keys())}"}
        
        # Open registry key
        key = winreg.OpenKey(hive_map[hive], key_path)
        
        try:
            # Read value
            value, value_type = winreg.QueryValueEx(key, value_name)
            
            # Convert value type to string
            type_map = {
                winreg.REG_BINARY: "REG_BINARY",
                winreg.REG_DWORD: "REG_DWORD",
                winreg.REG_DWORD_LITTLE_ENDIAN: "REG_DWORD_LITTLE_ENDIAN",
                winreg.REG_DWORD_BIG_ENDIAN: "REG_DWORD_BIG_ENDIAN",
                winreg.REG_EXPAND_SZ: "REG_EXPAND_SZ",
                winreg.REG_LINK: "REG_LINK",
                winreg.REG_MULTI_SZ: "REG_MULTI_SZ",
                winreg.REG_NONE: "REG_NONE",
                winreg.REG_QWORD: "REG_QWORD",
                winreg.REG_QWORD_LITTLE_ENDIAN: "REG_QWORD_LITTLE_ENDIAN",
                winreg.REG_SZ: "REG_SZ"
            }
            
            value_type_str = type_map.get(value_type, f"UNKNOWN({value_type})")
            
            # Format value for JSON serialization
            if isinstance(value, bytes):
                value_formatted = value.hex()
            elif isinstance(value, list):
                value_formatted = [str(v) for v in value]
            else:
                value_formatted = str(value)
            
            result = {
                "hive": hive,
                "key_path": key_path,
                "value_name": value_name,
                "value": value_formatted,
                "type": value_type_str,
                "raw_type": value_type
            }
            
            return {
                "success": True,
                "data": result
            }
            
        finally:
            winreg.CloseKey(key)
            
    except FileNotFoundError:
        return {"success": False, "error": f"Registry key or value not found: {hive}\\{key_path}\\{value_name}"}
    except Exception as e:
        logger.error(f"Failed to read registry value {hive}\\{key_path}\\{value_name}: {e}")
        return {"success": False, "error": str(e)}

@app.post("/registry/write")
async def write_registry_value(hive: str = Query("HKEY_CURRENT_USER", description="Registry hive"), key_path: str = Query(..., description="Registry key path"), value_name: str = Query(..., description="Value name"), value_type: str = Query("REG_SZ", description="Value type: REG_SZ, REG_DWORD, REG_BINARY, etc."), value: str = Query(..., description="Value to write")):
    """
    Write a registry value
    
    Args:
        hive: Registry hive
        key_path: Registry key path
        value_name: Value name
        value_type: Value type
        value: Value to write
        
    Returns:
        Confirmation of registry write
    """
    try:
        # Map hive names to winreg constants
        hive_map = {
            "HKEY_CLASSES_ROOT": winreg.HKEY_CLASSES_ROOT,
            "HKEY_CURRENT_USER": winreg.HKEY_CURRENT_USER,
            "HKEY_LOCAL_MACHINE": winreg.HKEY_LOCAL_MACHINE,
            "HKEY_USERS": winreg.HKEY_USERS,
            "HKEY_CURRENT_CONFIG": winreg.HKEY_CURRENT_CONFIG
        }
        
        if hive not in hive_map:
            return {"success": False, "error": f"Invalid hive: {hive}. Must be one of: {list(hive_map.keys())}"}
        
        # Map value types to winreg constants
        type_map = {
            "REG_SZ": winreg.REG_SZ,
            "REG_DWORD": winreg.REG_DWORD,
            "REG_BINARY": winreg.REG_BINARY,
            "REG_MULTI_SZ": winreg.REG_MULTI_SZ,
            "REG_EXPAND_SZ": winreg.REG_EXPAND_SZ,
            "REG_QWORD": winreg.REG_QWORD
        }
        
        if value_type not in type_map:
            return {"success": False, "error": f"Invalid value type: {value_type}. Must be one of: {list(type_map.keys())}"}
        
        # Convert value to appropriate type
        if value_type == "REG_DWORD":
            try:
                value_converted = int(value)
            except ValueError:
                return {"success": False, "error": f"Invalid DWORD value: {value}. Must be an integer."}
        elif value_type == "REG_QWORD":
            try:
                value_converted = int(value)
            except ValueError:
                return {"success": False, "error": f"Invalid QWORD value: {value}. Must be an integer."}
        elif value_type == "REG_BINARY":
            try:
                value_converted = bytes.fromhex(value)
            except ValueError:
                return {"success": False, "error": f"Invalid binary value: {value}. Must be hex string."}
        elif value_type == "REG_MULTI_SZ":
            value_converted = value.split('\0') if '\0' in value else value.split(',')
        else:  # REG_SZ, REG_EXPAND_SZ
            value_converted = value
        
        # Open or create registry key
        try:
            key = winreg.OpenKey(hive_map[hive], key_path, 0, winreg.KEY_WRITE)
        except FileNotFoundError:
            # Create the key if it doesn't exist
            key = winreg.CreateKey(hive_map[hive], key_path)
        
        try:
            # Write value
            winreg.SetValueEx(key, value_name, 0, type_map[value_type], value_converted)
            
            return {
                "success": True,
                "data": {
                    "message": f"Registry value written successfully: {hive}\\{key_path}\\{value_name}",
                    "hive": hive,
                    "key_path": key_path,
                    "value_name": value_name,
                    "value_type": value_type,
                    "value": value
                }
            }
            
        finally:
            winreg.CloseKey(key)
            
    except Exception as e:
        logger.error(f"Failed to write registry value {hive}\\{key_path}\\{value_name}: {e}")
        return {"success": False, "error": str(e)}

# Note: Continuing with remaining Tier 3 endpoints in next iteration
# Current count: 2 existing + 2 new = 4/30 Tier 3 endpoints

# Initialize endpoint count
@app.on_event("startup")
async def startup_event():
    """Initialize endpoint count on startup"""
    global endpoint_count
    endpoint_count = len([route for route in app.routes if hasattr(route, "methods")])
    logger.info(f"Windows API Ultimate started with {endpoint_count} endpoints")

if __name__ == "__main__":
    uvicorn.run(
        "windows_api_ultimate:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info"
    )
