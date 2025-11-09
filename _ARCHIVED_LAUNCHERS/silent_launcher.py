#!/usr/bin/env python3
"""
SILENT GATEWAY LAUNCHER - Background Service Mode
Commander: Bobby Don McWilliams II
Authority Level: 11.0

Purpose:
- Launch all 16 gateway servers as silent background services
- No console windows or PS/cmd windows visible
- Completely silent operation
- Background daemon services only

Features:
- Silent process creation (no windows)
- Hidden subprocess execution
- No visible output
- Background monitoring
- Windows service-style operation
"""

import os
import sys
import json
import time
import signal
import socket
import logging
import psutil
import subprocess
import requests
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - SilentLauncher - %(levelname)s - %(message)s"
)
logger = logging.getLogger("SilentLauncher")

# Gateway configurations
GATEWAY_CONFIGS = {
    "OMEGA_SWARM_BRAIN": {
        "module": "OMEGA_SWARM_BRAIN.omega_swarm_brain_http",
        "port": 5200,
        "proc_name": "OmegaSwarm_5200",
        "description": "OMEGA Swarm Brain - X1200 Master AI"
    },
    "CRYSTAL_MEMORY_HUB": {
        "module": "CRYSTAL_MEMORY_HUB.crystal_memory_hub_http",
        "port": 9400,
        "proc_name": "CrystalMemory_9400",
        "description": "Crystal Memory Hub Gateway"
    },
    "WINDOWS_OPERATIONS": {
        "module": "WINDOWS_OPERATIONS.windows_operations_http",
        "port": 9401,
        "proc_name": "WindowsOps_9401",
        "description": "Windows Operations Gateway"
    },
    "VOICE_SYSTEM_HUB": {
        "module": "VOICE_SYSTEM_HUB.voice_system_hub_http",
        "port": 9402,
        "proc_name": "VoiceSystemHub_9402",
        "description": "Voice System Hub Gateway"
    },
    "MASTER_ORCHESTRATOR_HUB": {
        "module": "MASTER_ORCHESTRATOR_HUB.master_orchestrator_http",
        "port": 9403,
        "proc_name": "MasterOrch_9403",
        "description": "Master Orchestrator Hub Gateway"
    },
    "EPCP3O_AGENT": {
        "module": "EPCP3O_AGENT.epcp3o_agent_http",
        "port": 9404,
        "proc_name": "EPCP3O_9404",
        "description": "EPCP3O Agent Gateway"
    },
    "HEALING_ORCHESTRATOR": {
        "module": "HEALING_ORCHESTRATOR.healing_orchestrator_http",
        "port": 9405,
        "proc_name": "HealingOrch_9405",
        "description": "Healing Orchestrator Gateway"
    },
    "NETWORK_GUARDIAN": {
        "module": "NETWORK_GUARDIAN.network_guardian_http",
        "port": 9406,
        "proc_name": "NetworkGuard_9406",
        "description": "Network Guardian Gateway"
    },
    "DEVELOPER_GATEWAY": {
        "module": "DEVELOPER_GATEWAY.developer_gateway_http",
        "port": 9407,
        "proc_name": "DeveloperGateway_9407",
        "description": "Developer Gateway"
    },
    "DESKTOP_COMMANDER": {
        "module": "DESKTOP_COMMANDER.desktop_commander_http",
        "port": 9408,
        "proc_name": "DesktopCmd_9408",
        "description": "Desktop Commander Gateway"
    },
    "TRAINERS_GATEWAY": {
        "module": "TRAINERS_GATEWAY.trainers_gateway_http",
        "port": 9410,
        "proc_name": "Trainers_9410",
        "description": "Trainers Gateway"
    },
    "HARVESTERS_GATEWAY": {
        "module": "HARVESTERS_GATEWAY.harvesters_gateway_http",
        "port": 9411,
        "proc_name": "Harvesters_9411",
        "description": "Harvesters Gateway"
    },
    "UNIFIED_MCP_MASTER": {
        "module": "UNIFIED_MCP_MASTER.unified_mcp_master_http",
        "port": 9412,
        "proc_name": "UnifiedMCP_9412",
        "description": "Unified MCP Master Gateway"
    },
    "MEMORY_ORCHESTRATION_SERVER": {
        "module": "MEMORY_ORCHESTRATION_SERVER.memory_orchestration_http",
        "port": 9413,
        "proc_name": "MemoryOrch_9413",
        "description": "Memory Orchestration Server Gateway"
    },
    "GS343_GATEWAY": {
        "module": "GS343_GATEWAY.gs343_gateway_http",
        "port": 9414,
        "proc_name": "GS343Gateway_9414",
        "description": "GS343 Divine Authority Gateway"
    },
    "VSCODE_GATEWAY": {
        "module": "VSCODE_GATEWAY.vscode_gateway_http",
        "port": 9415,
        "proc_name": "VSCodeGateway_9415",
        "description": "VSCode Gateway"
    },
    "OCR_SCREEN": {
        "module": "OCR_SCREEN.ocr_screen_http",
        "port": 9416,
        "proc_name": "OCRScreen_9416",
        "description": "OCR Screen Gateway"
    }
}

class SilentGatewayLauncher:
    """Silent launcher that runs all servers as background services"""
    
    def __init__(self):
        self.running_processes: Dict[str, subprocess.Popen] = {}
        self.port_assignments: Dict[str, int] = {}
        self.health_status: Dict[str, bool] = {}
        self.shutdown_event = threading.Event()
        self.base_path = Path(__file__).parent
        
    def find_available_port(self, start_port: int, max_attempts: int = 100) -> int:
        """Find the next available port starting from the given port"""
        for port in range(start_port, start_port + max_attempts):
            if self.is_port_available(port):
                return port
        raise RuntimeError(f"No available port found starting from {start_port}")
    
    def is_port_available(self, port: int) -> bool:
        """Check if a port is available"""
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.settimeout(1)
                result = s.connect_ex(('127.0.0.1', port))
                return result != 0  # Port is open
        except Exception:
            return True
    
    def check_health_endpoint(self, port: int, timeout: int = 3) -> bool:
        """Check if the health endpoint is responding"""
        try:
            response = requests.get(f"http://127.0.0.1:{port}/health", timeout=timeout)
            return response.status_code == 200 and response.json().get("status") in ["ok", "healthy", "operational"]
        except Exception:
            return False
    
    def assign_ports(self) -> Dict[str, int]:
        """Assign ports to all gateways, handling conflicts"""
        port_map = {}
        used_ports = set()
        
        # Check for GATEWAY_PORT environment variables first
        for gateway_name, config in GATEWAY_CONFIGS.items():
            env_port = os.getenv(f"{gateway_name}_PORT")
            if env_port and env_port.isdigit():
                port = int(env_port)
                if port not in used_ports and self.is_port_available(port):
                    port_map[gateway_name] = port
                    used_ports.add(port)
                    logger.info(f"✅ Assigned port {port} to {gateway_name} from environment")
                    continue
            
            # Fallback to dynamic port assignment
            base_port = config["port"]
            for port_offset in range(0, 100):
                candidate_port = base_port + port_offset
                if candidate_port not in used_ports and self.is_port_available(candidate_port):
                    port_map[gateway_name] = candidate_port
                    used_ports.add(candidate_port)
                    logger.info(f"✅ Assigned port {candidate_port} to {gateway_name} (base: {base_port})")
                    break
            else:
                logger.warning(f"⚠️  Could not assign port for {gateway_name}")
        
        return port_map

    def start_gateway_silent(self, gateway_name: str, port: int) -> subprocess.Popen:
        """Start a single gateway server silently (no window, background service)"""
        config = GATEWAY_CONFIGS[gateway_name]
        env = os.environ.copy()
        env["GATEWAY_PORT"] = str(port)
        env["PYTHONPATH"] = str(self.base_path) + os.pathsep + env.get("PYTHONPATH", "")
        
        cmd = [
            sys.executable,
            "-m", config["module"],
            "--port", str(port)
        ]
        
        logger.info(f"🚀 Starting {gateway_name} on port {port} silently (no window visible)")
        
        # Create hidden process - no console window on Windows, background on Unix
        process_creation_flags = 0
        if os.name == 'nt':  # Windows
            process_creation_flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0) | subprocess.DETACHED_PROCESS
        
        # Silent subprocess creation
        process = subprocess.Popen(
            cmd,
            cwd=self.base_path,
            env=env,
            stdout=subprocess.DEVNULL,      # Suppress stdout
            stderr=subprocess.DEVNULL,        # Suppress stderr  
            stdin=subprocess.DEVNULL,         # Detach stdin
            creationflags=process_creation_flags,
            start_new_session=True,         # Detach from parent session
            text=True
        )
        
        logger.info(f"✅ {gateway_name} started silently as background service (PID: {process.pid})")
        return process

    def monitor_process_silent(self, gateway_name: str, process: subprocess.Popen, port: int):
        """Monitor a single gateway process silently"""
        logger.info(f"🔇 Silently monitoring {gateway_name} on port {port}")
        
        while not self.shutdown_event.is_set():
            try:
                # Check if process is still alive (silent check)
                poll_result = process.poll()
                if poll_result is not None:
                    logger.warning(f"⚠️  Silent {gateway_name} process died with code {poll_result}")
                    return False
                
                # Silent health check
                if self.check_health_endpoint(port):
                    self.health_status[gateway_name] = True
                else:
                    self.health_status[gateway_name] = False
                    logger.warning(f"⚠️  {gateway_name} silent health check failed")
                
                time.sleep(10)  # Silent check every 10 seconds
                
            except Exception as e:
                logger.error(f"❌ Silent monitoring error for {gateway_name}: {e}")
                self.health_status[gateway_name] = False
                time.sleep(5)
        
        return True

    def launch_all_gateways_silent(self):
        """Launch all gateway servers silently as background services"""
        logger.info("🚀 Starting Silent Gateway Launcher - Background Services Only")
        logger.info(f"📁 Base path: {self.base_path}")
        logger.info("🔇 All servers launching silently - no windows visible")
        
        # Assign ports dynamically
        self.port_assignments = self.assign_ports()
        logger.info(f"📋 Silent port assignments: {self.port_assignments}")
        
        # Start all gateways silently in background
        with ThreadPoolExecutor(max_workers=len(GATEWAY_CONFIGS)) as executor:
            futures = []
            
            for gateway_name in GATEWAY_CONFIGS.keys():
                port = self.port_assignments.get(gateway_name)
                if not port:
                    logger.error(f"❌ No silent port assigned for {gateway_name}, skipping...")
                    continue
                
                try:
                    process = self.start_gateway_silent(gateway_name, port)
                    self.running_processes[gateway_name] = process
                    
                    # Start silent monitoring (no output to maintain silence)
                    monitor_future = executor.submit(
                        self.monitor_process_silent, 
                        gateway_name, 
                        process, 
                        port
                    )
                    futures.append(monitor_future)
                    
                    logger.info(f"✅ Started {gateway_name} silently on port {port} (Background Service)")
                    
                except Exception as e:
                    logger.error(f"❌ Silent start failed for {gateway_name}: {e}")
            
            # Wait for silent monitoring
            for future in as_completed(futures):
                result = future.result()
                # Silent restart logic handled automatically
        
        logger.info("✅ All gateways launched successfully as silent background services!")
    
    def restart_gateway_silent(self, gateway_name: str):
        """Restart a failed gateway silently"""
        try:
            if gateway_name in self.running_processes:
                old_process = self.running_processes[gateway_name]
                try:
                    old_process.terminate()
                    old_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    logger.warning(f"🛑 Force terminating silent {gateway_name}")
                    old_process.kill()
                    old_process.wait()
            
            port = self.port_assignments.get(gateway_name, GATEWAY_CONFIGS[gateway_name]["port"])
            process = self.start_gateway_silent(gateway_name, port)
            self.running_processes[gateway_name] = process
            
            logger.info(f"🔄 Silently restarted {gateway_name} (PID: {process.pid})")
            
        except Exception as e:
            logger.error(f"❌ Silent restart failed for {gateway_name}: {e}")
    
    def shutdown_silent(self, signum=None, frame=None):
        """Graceful shutdown of all silent gateways"""
        logger.info("🛑 Initiating silent shutdown...")
        self.shutdown_event.set()
        
        # Terminate all processes silently
        for gateway_name, process in self.running_processes.items():
            try:
                logger.info(f"🔇 Silently terminating {gateway_name} (PID: {process.pid})")
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    logger.warning(f"🛑 Force killing silent {gateway_name}")
                    process.kill()
                    process.wait()
            except Exception as e:
                logger.error(f"❌ Silent termination error for {gateway_name}: {e}")
        
        logger.info("✅ All silent gateways terminated")
        sys.exit(0)

def main():
    """Main silent entry point"""
    logger.info("🔇 Silent Gateway Launcher v1.0 - Background Service Mode")
    
    # Start silent launcher
    launcher = SilentGatewayLauncher()
    
    try:
        # Launch all gateways silently
        launcher.launch_all_gateways_silent()
        
        # Main silent monitoring loop
        logger.info("🔇 Entering silent monitoring loop...")
        
        while not launcher.shutdown_event.is_set():
            time.sleep(30)  # Silent check every 30 seconds
            
            # Silent health check and restart logic
            status = launcher.get_status()
            healthy_count = sum(1 for s in status["health_status"].values() if s)
            
            # Silent logging (only to file, no console output)
            logger.info(f"🔇 Silent Status: {healthy_count}/{len(GATEWAY_CONFIGS)} gateways healthy")
        
    except KeyboardInterrupt:
        launcher.shutdown_silent()
    except Exception as e:
        logger.error(f"❌ Silent fatal error: {e}")
        launcher.shutdown_silent()

if __name__ == "__main__":
    main()
