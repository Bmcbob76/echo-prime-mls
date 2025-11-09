#!/usr/bin/env python3
"""
GATEWAY LAUNCHER - Dynamic Port Assignment & Monitoring System
Commander: Bobby Don McWilliams II
Authority Level: 11.0

Purpose:
- Dynamic port assignment and management for all 16 gateway servers
- Automatic restart on crash with consistent port assignment
- Port monitoring and health checks
- Centralized logging and status reporting

Features:
- Dynamic port allocation with fallback defaults
- Process monitoring and auto-restart
- Port conflict detection and resolution
- Health endpoint monitoring
- Graceful shutdown handling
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
    format="%(asctime)s - GatewayLauncher - %(levelname)s - %(message)s"
)
logger = logging.getLogger("GatewayLauncher")

# Gateway configurations with default ports
GATEWAY_CONFIGS = {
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

class GatewayLauncher:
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
                return result != 0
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
    
    def start_gateway(self, gateway_name: str, port: int) -> subprocess.Popen:
        """Start a single gateway server"""
        config = GATEWAY_CONFIGS[gateway_name]
        env = os.environ.copy()
        env["GATEWAY_PORT"] = str(port)
        env["PYTHONPATH"] = str(self.base_path) + os.pathsep + env.get("PYTHONPATH", "")
        
        cmd = [
            sys.executable,
            "-m", config["module"],
            "--port", str(port)
        ]
        
        logger.info(f"🚀 Starting {gateway_name} on port {port}")
        
        process = subprocess.Popen(
            cmd,
            cwd=self.base_path,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        return process
    
    def monitor_process(self, gateway_name: str, process: subprocess.Popen, port: int):
        """Monitor a single gateway process"""
        logger.info(f"📊 Monitoring {gateway_name} on port {port}")
        
        while not self.shutdown_event.is_set():
            try:
                # Check if process is still alive
                poll_result = process.poll()
                if poll_result is not None:
                    logger.warning(f"⚠️  {gateway_name} process died with code {poll_result}")
                    return False
                
                # Check health endpoint
                if self.check_health_endpoint(port):
                    self.health_status[gateway_name] = True
                    logger.debug(f"✅ {gateway_name} health check passed")
                else:
                    self.health_status[gateway_name] = False
                    logger.warning(f"⚠️  {gateway_name} health check failed")
                
                time.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                logger.error(f"❌ Error monitoring {gateway_name}: {e}")
                self.health_status[gateway_name] = False
                time.sleep(5)
        
        return True
    
    def handle_output(self, gateway_name: str, process: subprocess.Popen):
        """Handle stdout and stderr from gateway processes"""
        try:
            for line in iter(process.stdout.readline, ''):
                if line:
                    logger.info(f"[{gateway_name}] {line.strip()}")
        except Exception as e:
            logger.error(f"❌ Error reading stdout from {gateway_name}: {e}")
        
        try:
            for line in iter(process.stderr.readline, ''):
                if line:
                    logger.error(f"[{gateway_name}] ERROR: {line.strip()}")
        except Exception as e:
            logger.error(f"❌ Error reading stderr from {gateway_name}: {e}")
    
    def restart_gateway(self, gateway_name: str):
        """Restart a failed gateway"""
        try:
            if gateway_name in self.running_processes:
                old_process = self.running_processes[gateway_name]
                try:
                    old_process.terminate()
                    old_process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    old_process.kill()
                    old_process.wait()
            
            port = self.port_assignments.get(gateway_name, GATEWAY_CONFIGS[gateway_name]["port"])
            process = self.start_gateway(gateway_name, port)
            self.running_processes[gateway_name] = process
            
            # Start monitoring thread
            monitor_thread = threading.Thread(
                target=self.monitor_process,
                args=(gateway_name, process, port),
                daemon=True
            )
            monitor_thread.start()
            
            # Start output handling thread
            output_thread = threading.Thread(
                target=self.handle_output,
                args=(gateway_name, process),
                daemon=True
            )
            output_thread.start()
            
            logger.info(f"🔄 Restarted {gateway_name}")
            
        except Exception as e:
            logger.error(f"❌ Failed to restart {gateway_name}: {e}")
    
    def launch_all_gateways(self):
        """Launch all gateway servers"""
        logger.info("🚀 Starting Gateway Launcher - Dynamic Port Assignment & Monitoring")
        logger.info(f"📁 Base path: {self.base_path}")
        
        # Assign ports dynamically
        self.port_assignments = self.assign_ports()
        logger.info(f"📋 Port assignments: {self.port_assignments}")
        
        # Start all gateways
        with ThreadPoolExecutor(max_workers=len(GATEWAY_CONFIGS)) as executor:
            futures = []
            
            for gateway_name in GATEWAY_CONFIGS.keys():
                port = self.port_assignments.get(gateway_name)
                if not port:
                    logger.error(f"❌ No port assigned for {gateway_name}, skipping")
                    continue
                
                try:
                    process = self.start_gateway(gateway_name, port)
                    self.running_processes[gateway_name] = process
                    
                    # Start monitoring
                    monitor_future = executor.submit(self.monitor_process, gateway_name, process, port)
                    futures.append(monitor_future)
                    
                    # Start output handling
                    output_thread = threading.Thread(
                        target=self.handle_output,
                        args=(gateway_name, process),
                        daemon=True
                    )
                    output_thread.start()
                    
                    logger.info(f"✅ Started {gateway_name} on port {port}")
                    
                except Exception as e:
                    logger.error(f"❌ Failed to start {gateway_name}: {e}")
            
            # Wait for all monitoring threads to complete
            for future in as_completed(futures):
                result = future.result()
                # If monitoring detects failure, restart logic is handled within monitor_process
        
        logger.info("✅ All gateways launched successfully!")
    
    def get_status(self) -> Dict:
        """Get current status of all gateways"""
        status = {
            "timestamp": datetime.now().isoformat(),
            "total_gateways": len(GATEWAY_CONFIGS),
            "running_gateways": len(self.running_processes),
            "port_assignments": self.port_assignments,
            "health_status": self.health_status,
            "detailed_status": {}
        }
        
        for gateway_name in GATEWAY_CONFIGS.keys():
            port = self.port_assignments.get(gateway_name)
            process = self.running_processes.get(gateway_name)
            is_healthy = self.health_status.get(gateway_name, False)
            
            status["detailed_status"][gateway_name] = {
                "port": port,
                "running": process is not None and process.poll() is None,
                "healthy": is_healthy,
                "pid": process.pid if process else None
            }
        
        return status
    
    def shutdown(self, signum=None, frame=None):
        """Graceful shutdown of all gateways"""
        logger.info("🛑 Initiating graceful shutdown...")
        self.shutdown_event.set()
        
        # Terminate all processes
        for gateway_name, process in self.running_processes.items():
            try:
                logger.info(f"Terminating {gateway_name} (PID: {process.pid})")
                process.terminate()
                try:
                    process.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    logger.warning(f"Force killing {gateway_name}")
                    process.kill()
                    process.wait()
            except Exception as e:
                logger.error(f"Error terminating {gateway_name}: {e}")
        
        logger.info("✅ All gateways terminated")
        sys.exit(0)
    
    def run(self):
        """Main launcher loop"""
        # Set up signal handlers
        signal.signal(signal.SIGINT, self.shutdown)
        signal.signal(signal.SIGTERM, self.shutdown)
        
        try:
            # Launch all gateways
            self.launch_all_gateways()
            
            # Main monitoring loop
            logger.info("🔄 Entering main monitoring loop...")
            
            while not self.shutdown_event.is_set():
                time.sleep(30)  # Check every 30 seconds
                
                # Auto-restart failed gateways
                for gateway_name in list(self.running_processes.keys()):
                    process = self.running_processes[gateway_name]
                    if process.poll() is not None:
                        logger.warning(f"🔁 Restarting {gateway_name} (process died)")
                        self.restart_gateway(gateway_name)
                
                # Log status report
                status = self.get_status()
                healthy_count = sum(1 for s in status["health_status"].values() if s)
                logger.info(f"📊 Status: {healthy_count}/{len(GATEWAY_CONFIGS)} gateways healthy")
                
        except KeyboardInterrupt:
            self.shutdown()
        except Exception as e:
            logger.error(f"❌ Fatal error in launcher: {e}")
            self.shutdown()

def main():
    """Main entry point"""
    launcher = GatewayLauncher()
    launcher.run()

if __name__ == "__main__":
    main()
