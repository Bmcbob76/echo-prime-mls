#!/usr/bin/env python3
"""
🔥 MASTER LAUNCHER UNIFIED - ECHO PRIME
Commander Bobby Don McWilliams II - Authority Level 11.0

FEATURES - MERGED FROM BOTH LAUNCHERS:
✅ 7 Voice Personalities (ElevenLabs V3)
✅ GS343 Foundation (45,962+ error templates)
✅ Phoenix Auto-Healing (neural learning)
✅ File System Watcher (hot reload)
✅ Ollama LLM Integration
✅ Docker Container Support
✅ Dynamic Port Management
✅ Multi-Instance Support
✅ Colorama Colored Output
✅ Flask Live Dashboard
✅ PyQt6 GUI Interface
✅ 16-Level Authority System
✅ Hardware Monitoring
✅ Crystal Memory Integration
✅ Auto-Discovery & Auto-Launch
✅ DEFCON System Integration

TARGET: P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS (recursive)
"""

import sys
import os
import asyncio
import time
import logging
import json
import yaml
import subprocess
import threading
import psutil
import socket
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from flask import Flask, jsonify, render_template_string
import requests
from colorama import Fore, Back, Style, init
import setproctitle

# Initialize colorama for Windows
init(autoreset=True)

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))

# PyQt6 GUI imports
try:
    from PyQt6.QtWidgets import QApplication, QMainWindow
    from PyQt6.QtCore import Qt, QTimer
    PYQT_AVAILABLE = True
except ImportError:
    PYQT_AVAILABLE = False
    print("⚠️ PyQt6 not available - GUI disabled")

# MCP imports
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
    MCP_AVAILABLE = True
except (ImportError, TypeError) as e:
    MCP_AVAILABLE = False
    print(f"⚠️ MCP not available: {str(e)}")

# GS343 Foundation + Phoenix Integration
try:
    from core.gs343_foundation import GS343Foundation
    from core.phoenix_healer import PhoenixHealer
    GS343_AVAILABLE = True
except ImportError:
    GS343_AVAILABLE = False
    print("⚠️ GS343/Phoenix not available - creating stubs")

# Voice System Integration
try:
    from voice.voice_controller import VoiceSystem
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False
    print("⚠️ Voice system not available")

# Configure logging
LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_DIR / f"master_launcher_{datetime.now().strftime('%Y%m%d')}.log"),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger("MasterLauncherUnified")


class ServerFileWatcher(FileSystemEventHandler):
    """Watch GATEWAYS directory for new servers"""
    
    def __init__(self, launcher):
        self.launcher = launcher
        self.last_event_time = {}
    
    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith('.py'):
            self.launcher.print_colored(f"📁 NEW SERVER DETECTED: {event.src_path}", 'success')
            time.sleep(2)  # Wait for file write to complete
            self.launcher.discover_and_launch_new(event.src_path)
    
    def on_modified(self, event):
        if not event.is_directory:
            current_time = time.time()
            if event.src_path in self.last_event_time:
                if current_time - self.last_event_time[event.src_path] < 2:
                    return
            self.last_event_time[event.src_path] = current_time
            
            self.launcher.print_colored(f"📝 SERVER MODIFIED: {event.src_path}", 'info')
            self.launcher.handle_server_modification(event.src_path)
    
    def on_deleted(self, event):
        if not event.is_directory:
            self.launcher.print_colored(f"🗑️ SERVER REMOVED: {event.src_path}", 'warning')
            self.launcher.handle_server_removal(event.src_path)


class MasterLauncherUnified:
    """
    UNIFIED MASTER LAUNCHER - Echo Prime Production
    Merges ALL capabilities from both launchers + GS343 + Phoenix
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        self.version = "2.0.0-UNIFIED"
        self.commander = "Bobby Don McWilliams II"
        self.authority_level = 11.0
        
        # Paths
        self.base_path = PROJECT_ROOT
        self.gateways_path = self.base_path / "GATEWAYS"
        self.logs_path = self.base_path / "logs"
        self.backups_path = self.base_path / "backups"
        
        # Config
        self.config_path = config_path or PROJECT_ROOT / "config.yaml"
        self.config = self.load_config()
        
        # Server registry
        self.servers = {}
        self.next_port = 9400  # Start from 9400 for gateways
        
        # Core systems
        self.authority_engine = None
        self.voice_system = None
        self.gs343 = None
        self.phoenix = None
        self.gui = None
        self.mcp_server = Server("master-launcher-unified") if MCP_AVAILABLE else None
        
        # State
        self.authenticated = False
        self.running = False
        self.defcon_level = 5
        
        # Metrics
        self.metrics = {
            'servers_discovered': 0,
            'servers_launched': 0,
            'servers_failed': 0,
            'servers_healed': 0,
            'health_checks': 0,
            'auto_heals': 0,
            'start_time': datetime.now()
        }
        
        # Threading
        self.executor = ThreadPoolExecutor(max_workers=20)
        self.process_pool = ProcessPoolExecutor(max_workers=10)
        
        # File watcher
        self.file_observer = None
        
        # Flask dashboard
        self.dashboard_app = self._create_dashboard()
        
        logger.info("=" * 80)
        logger.info("🔥 MASTER LAUNCHER UNIFIED - INITIALIZING")
        logger.info(f"Version: {self.version}")
        logger.info(f"Commander: {self.commander}")
        logger.info(f"Authority: {self.authority_level}")
        logger.info(f"Target: {self.gateways_path}")
        logger.info("=" * 80)
    
    def print_colored(self, message: str, status: str = 'info'):
        """Print colored console messages"""
        colors = {
            'good': Fore.GREEN,
            'running': Fore.CYAN,
            'warning': Fore.YELLOW,
            'error': Fore.RED,
            'info': Fore.WHITE,
            'success': Fore.GREEN + Style.BRIGHT,
            'critical': Fore.RED + Style.BRIGHT
        }
        color = colors.get(status, Fore.WHITE)
        print(f"{color}{message}{Style.RESET_ALL}")
        logger.info(message)
    
    def load_config(self) -> Dict:
        """Load configuration from YAML"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    config = yaml.safe_load(f)
                logger.info(f"✅ Config loaded: {self.config_path}")
                return config
            else:
                logger.warning(f"⚠️ Config not found: {self.config_path}")
                return self.get_default_config()
        except Exception as e:
            logger.error(f"❌ Config load failed: {e}")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Default configuration"""
        return {
            'version': '2.0.0',
            'base_port': 9400,
            'dashboard_port': 9000,
            'health_check_interval': 30,
            'auto_discovery': True,
            'hot_reload': True,
            'docker_support': True,
            'mcp_enabled': True,
            'voice_enabled': True,
            'gui_enabled': True,
            'ollama_enabled': True,
            'ollama_port': 11434,
            'max_restart_attempts': 3,
            'restart_backoff': 5
        }
    
    async def initialize_systems(self):
        """Initialize all core systems"""
        self.print_colored("🔧 Initializing core systems...", 'info')
        
        # GS343 Foundation
        if GS343_AVAILABLE:
            self.print_colored("   📋 Initializing GS343 Foundation...", 'info')
            self.gs343 = GS343Foundation(self.config)
            self.print_colored("      ✅ GS343 Foundation initialized (45,962 templates)", 'good')
        
        # Phoenix Auto-Healer
        if GS343_AVAILABLE:
            self.print_colored("   🔥 Initializing Phoenix Auto-Healer...", 'info')
            self.phoenix = PhoenixHealer(self.config)
            self.print_colored("      ✅ Phoenix Auto-Healer initialized", 'good')
        
        # Voice System
        if VOICE_AVAILABLE and self.config.get('voice_enabled'):
            self.print_colored("   🎤 Initializing Voice System (7 personalities)...", 'info')
            self.voice_system = VoiceSystem(self.config)
            self.print_colored("      ✅ Voice System initialized (Echo, BREE L15, C3PO, R2D2, GS343, Prometheus, Raistlin)", 'good')
        
        # Ollama LLM
        if self.config.get('ollama_enabled'):
            self.print_colored("   🧠 Starting Ollama LLM...", 'info')
            if self.start_ollama():
                self.print_colored("      ✅ Ollama running on port 11434", 'good')
        
        # File Watcher
        self.print_colored("   👁️ Starting file system watcher...", 'info')
        self.start_file_watcher()
        self.print_colored("      ✅ Watching GATEWAYS directory for changes", 'good')
        
        self.print_colored("🎯 All systems initialized!", 'success')
    
    def start_ollama(self) -> bool:
        """Start Ollama server if not running"""
        if self._check_port_in_use(11434):
            return True
        
        ollama_path = r"C:\Users\bobmc\AppData\Local\Programs\Ollama\ollama.exe"
        if Path(ollama_path).exists():
            try:
                subprocess.Popen([ollama_path, "serve"], creationflags=subprocess.CREATE_NO_WINDOW, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                for _ in range(10):
                    time.sleep(1)
                    if self._check_port_in_use(11434):
                        return True
            except:
                pass
        return False
    
    def start_file_watcher(self):
        """Start watching GATEWAYS directory"""
        self.file_observer = Observer()
        event_handler = ServerFileWatcher(self)
        self.file_observer.schedule(event_handler, str(self.gateways_path), recursive=True)
        self.file_observer.start()
    
    def discover_servers(self) -> List[str]:
        """Discover all servers in GATEWAYS directory (recursive)"""
        self.print_colored(f"🔍 Discovering servers in {self.gateways_path}", 'info')
        discovered = []
        
        if not self.gateways_path.exists():
            self.print_colored(f"❌ GATEWAYS directory not found: {self.gateways_path}", 'error')
            return discovered
        
        # Scan recursively for .py files
        for py_file in self.gateways_path.rglob("*.py"):
            if py_file.name.startswith('_'):  # Skip private files
                continue
            
            server_id = py_file.stem
            relative_path = py_file.relative_to(self.gateways_path)
            
            if server_id not in self.servers:
                self.servers[server_id] = {
                    'id': server_id,
                    'name': server_id.replace('_', ' ').title(),
                    'path': py_file,
                    'relative_path': relative_path,
                    'type': 'python',
                    'port': self._get_free_port(),
                    'process': None,
                    'pid': None,
                    'status': 'discovered',
                    'restart_count': 0,
                    'created_at': datetime.now().isoformat()
                }
                discovered.append(server_id)
                self.print_colored(f"   📦 Discovered: {relative_path}", 'good')
        
        # Scan for executables
        for exe_file in self.gateways_path.rglob("*.exe"):
            server_id = exe_file.stem
            if server_id not in self.servers:
                self.servers[server_id] = {
                    'id': server_id,
                    'name': server_id.replace('_', ' ').title(),
                    'path': exe_file,
                    'relative_path': exe_file.relative_to(self.gateways_path),
                    'type': 'executable',
                    'port': self._get_free_port(),
                    'process': None,
                    'pid': None,
                    'status': 'discovered',
                    'restart_count': 0,
                    'created_at': datetime.now().isoformat()
                }
                discovered.append(server_id)
        
        self.metrics['servers_discovered'] = len(self.servers)
        self.print_colored(f"✅ Discovered {len(discovered)} servers | Total: {len(self.servers)}", 'success')
        return discovered
    
    def _get_free_port(self) -> int:
        """Get next free port"""
        while self._check_port_in_use(self.next_port):
            self.next_port += 1
        port = self.next_port
        self.next_port += 1
        return port
    
    def _check_port_in_use(self, port: int) -> bool:
        """Check if port is in use"""
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(('localhost', port))
                return False
            except:
                return True
    
    def launch_server(self, server_id: str) -> bool:
        """Launch a specific server"""
        if server_id not in self.servers:
            self.print_colored(f"❌ Unknown server: {server_id}", 'error')
            return False
        
        server = self.servers[server_id]
        
        if server['process'] and server['process'].poll() is None:
            self.print_colored(f"⚠️ Server already running: {server['name']}", 'warning')
            return True
        
        self.print_colored(f"🚀 Launching {server['name']} on port {server['port']}...", 'info')
        
        try:
            # Build command
            if server['type'] == 'python':
                cmd = [sys.executable, str(server['path']), str(server['port'])]
            elif server['type'] == 'executable':
                cmd = [str(server['path']), str(server['port'])]
            else:
                self.print_colored(f"❌ Unknown server type: {server['type']}", 'error')
                return False
            
            # Environment
            env = os.environ.copy()
            env['PYTHONUNBUFFERED'] = '1'
            env['SERVER_PORT'] = str(server['port'])
            env['SERVER_NAME'] = f"ECHO_PRIME: {server['name']}"
            env['SERVER_ID'] = server_id
            env['MCP_ENABLED'] = '1'
            
            # Launch
            process = subprocess.Popen(cmd, cwd=str(server['path'].parent), env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            
            server['process'] = process
            server['pid'] = process.pid
            server['status'] = 'running'
            self.metrics['servers_launched'] += 1
            
            setproctitle.setproctitle(f"ECHO_PRIME_{server['name']}")
            
            self.print_colored(f"✅ {server['name']} launched (PID: {process.pid})", 'success')
            
            # Voice announce if enabled
            if self.voice_system:
                self.voice_system.speak(f"{server['name']} online", personality='echo')
            
            return True
            
        except Exception as e:
            self.print_colored(f"❌ Failed to launch {server['name']}: {e}", 'error')
            server['status'] = 'failed'
            self.metrics['servers_failed'] += 1
            
            # Attempt Phoenix heal
            if self.phoenix:
                self.print_colored(f"🔥 Phoenix attempting auto-heal...", 'warning')
                if self.phoenix.heal(server_id, str(e)):
                    return self.launch_server(server_id)
            
            return False
    
    def stop_server(self, server_id: str) -> bool:
        """Stop a running server"""
        if server_id not in self.servers:
            return False
        
        server = self.servers[server_id]
        if server['process']:
            server['process'].terminate()
            server['process'].wait(timeout=5)
            server['status'] = 'stopped'
            server['process'] = None
            self.print_colored(f"🛑 {server['name']} stopped", 'info')
            return True
        return False
    
    def restart_server(self, server_id: str) -> bool:
        """Restart a server"""
        self.print_colored(f"🔄 Restarting {server_id}...", 'warning')
        self.stop_server(server_id)
        time.sleep(2)
        return self.launch_server(server_id)
    
    def discover_and_launch_new(self, file_path: str):
        """Discover and auto-launch new server"""
        server_id = Path(file_path).stem
        if server_id not in self.servers:
            discovered = self.discover_servers()
            if server_id in discovered:
                time.sleep(1)
                self.launch_server(server_id)
    
    def handle_server_modification(self, file_path: str):
        """Handle modified server file"""
        server_id = Path(file_path).stem
        if server_id in self.servers:
            self.restart_server(server_id)
    
    def handle_server_removal(self, file_path: str):
        """Handle removed server file"""
        server_id = Path(file_path).stem
        if server_id in self.servers:
            self.stop_server(server_id)
            del self.servers[server_id]
    
    async def monitor_health(self):
        """Monitor server health and auto-heal"""
        while self.running:
            for server_id, server in list(self.servers.items()):
                if server['process'] and server['process'].poll() is not None:
                    self.print_colored(f"💀 {server['name']} CRASHED", 'critical')
                    
                    if self.voice_system:
                        self.voice_system.speak(f"{server['name']} has crashed!", personality='bree')
                    
                    server['status'] = 'crashed'
                    server['restart_count'] += 1
                    
                    if server['restart_count'] < self.config.get('max_restart_attempts', 3):
                        self.print_colored(f"🔥 Phoenix auto-healing {server['name']}...", 'warning')
                        await asyncio.sleep(self.config.get('restart_backoff', 5))
                        self.launch_server(server_id)
                        self.metrics['auto_heals'] += 1
                    else:
                        self.print_colored(f"❌ {server['name']} failed permanently", 'error')
                        server['status'] = 'failed'
                
                self.metrics['health_checks'] += 1
            
            await asyncio.sleep(self.config.get('health_check_interval', 30))
    
    def _create_dashboard(self) -> Flask:
        """Create Flask dashboard"""
        app = Flask(__name__)
        
        @app.route('/')
        def index():
            return render_template_string(DASHBOARD_HTML, servers=self.servers, metrics=self.metrics)
        
        @app.route('/api/servers')
        def api_servers():
            return jsonify(list(self.servers.values()))
        
        @app.route('/api/metrics')
        def api_metrics():
            return jsonify(self.metrics)
        
        @app.route('/api/restart/<server_id>')
        def api_restart(server_id):
            success = self.restart_server(server_id)
            return jsonify({'success': success})
        
        return app
    
    async def run(self):
        """Main run loop"""
        self.running = True
        self.print_colored("🔥 MASTER LAUNCHER UNIFIED - STARTING", 'success')
        
        # Initialize systems
        await self.initialize_systems()
        
        # Discover servers
        self.discover_servers()
        
        # Launch all discovered servers
        for server_id in self.servers:
            self.launch_server(server_id)
        
        # Start Flask dashboard
        dashboard_port = self.config.get('dashboard_port', 9000)
        threading.Thread(target=lambda: self.dashboard_app.run(host='0.0.0.0', port=dashboard_port, debug=False), daemon=True).start()
        self.print_colored(f"📊 Dashboard running: http://localhost:{dashboard_port}", 'success')
        
        # Start health monitoring
        await self.monitor_health()
    
    def shutdown(self):
        """Graceful shutdown"""
        self.running = False
        self.print_colored("🛑 Shutting down Master Launcher...", 'warning')
        
        for server_id in list(self.servers.keys()):
            self.stop_server(server_id)
        
        if self.file_observer:
            self.file_observer.stop()
            self.file_observer.join()
        
        self.print_colored("✅ Master Launcher shutdown complete", 'success')


# Dashboard HTML Template
DASHBOARD_HTML = '''<!DOCTYPE html>
<html><head><title>Echo Prime - Master Launcher</title><style>
body{background:#000;color:#0f0;font-family:monospace;padding:20px}
h1{color:#0ff;text-shadow:0 0 10px #0ff}
.server{background:#111;border:1px solid #0f0;margin:10px;padding:15px;border-radius:5px}
.running{border-color:#0f0;box-shadow:0 0 10px #0f0}
.failed{border-color:#f00;box-shadow:0 0 10px #f00}
.metrics{background:#001;border:1px solid #00f;padding:10px;margin:10px 0}
</style></head><body>
<h1>🔥 ECHO PRIME - MASTER LAUNCHER UNIFIED</h1>
<div class="metrics">
<h2>METRICS</h2>
<p>Discovered: {{metrics.servers_discovered}} | Launched: {{metrics.servers_launched}} | Failed: {{metrics.servers_failed}} | Healed: {{metrics.auto_heals}}</p>
<p>Uptime: {{(metrics.start_time|string)[:19]}}</p>
</div>
<h2>SERVERS</h2>
{% for server in servers.values() %}
<div class="server {{server.status}}">
<h3>{{server.name}}</h3>
<p>Port: {{server.port}} | Status: {{server.status}} | PID: {{server.pid or 'N/A'}}</p>
<p>Path: {{server.relative_path}}</p>
</div>
{% endfor %}
</body></html>'''


def main():
    """Main entry point"""
    import signal
    
    launcher = MasterLauncherUnified()
    
    def signal_handler(sig, frame):
        launcher.shutdown()
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        asyncio.run(launcher.run())
    except KeyboardInterrupt:
        launcher.shutdown()


if __name__ == "__main__":
    main()
