#!/usr/bin/env python3
"""
MASTER LAUNCHER ULTIMATE
Commander Bobby Don McWilliams II - Authority Level 11.0
The Sovereign Architect

The most advanced, comprehensive, and powerful server management system ever created.
98+ features, 5 voice personalities, Commander Level 11.0 authority.
"""

import sys
import os
import asyncio
import subprocess
from pathlib import Path
from datetime import datetime
import yaml
import logging
from typing import Dict, List, Optional
import argparse

# Add project root to path
PROJECT_ROOT = Path(__file__).parent
sys.path.insert(0, str(PROJECT_ROOT))
# Ensure repository root is importable for 'MLS.*' imports (parent of MLS)
try:
    sys.path.insert(0, str(PROJECT_ROOT.parent.parent))
except Exception:
    pass

# Import core modules (will be created)
try:
    from authentication.commander_auth import AuthorityEngine, authenticate_commander
    from voice.voice_controller import VoiceSystem
    from core.gs343_foundation import GS343Foundation
    from core.phoenix_healer import PhoenixHealer
    from gui.master_gui import MasterLauncherGUI
    from discovery.server_discovery import ServerDiscovery
except ImportError as e:
    print(f"⚠️  Core module import warning: {e}")
    print("   Some features will be unavailable until modules are implemented.")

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

logger = logging.getLogger("MasterLauncher")

# Optional env loader for centralized API keychain
try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except Exception:
    DOTENV_AVAILABLE = False

def load_env_from_config(cfg: dict) -> None:
    """Load API keys/env from config.paths.api_keychain if present (non-destructive)."""
    try:
        api_env_path = None
        try:
            from pathlib import Path as _P
            api_env_path = _P(cfg.get('paths', {}).get('api_keychain', '') or '')
        except Exception:
            api_env_path = None

        if api_env_path and api_env_path.exists():
            if DOTENV_AVAILABLE:
                load_dotenv(dotenv_path=str(api_env_path), override=False)
                logger.info(f"Env loaded from {api_env_path}")
            else:
                # Minimal parser: KEY=VALUE per line; ignore comments/empties
                for line in api_env_path.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())
                logger.info(f"Env loaded (manual) from {api_env_path}")
        else:
            logger.debug("No api_keychain path or file not found; skipping env load")
    except Exception as e:
        logger.warning(f"Env load failed: {e}")

class MasterLauncherUltimate:
    """
    Master Launcher Ultimate - The Sovereign Server Management System
    
    Features:
    - 98+ core features across 19 categories
    - 5 voice personalities (Echo, Bree Level 15, C3PO, R2D2, GS343)
    - Commander Level 11.0 authority system
    - GS343 Foundation with 45,962+ error templates
    - Phoenix Auto-Healing with neural learning
    - Beautiful PyQt6 GUI
    - Hardware monitoring (OpenHardwareMonitor)
    - Crystal Memory integration
    - Token efficiency system
    """
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize Master Launcher Ultimate"""
        self.version = "1.0.0"
        self.commander = "Bobby Don McWilliams II"
        self.authority_level = 11.0
        
        # Load configuration
        self.config_path = config_path or PROJECT_ROOT / "config.yaml"
        self.config = self.load_config()
        # Load centralized API keychain env
        try:
            load_env_from_config(self.config)
        except Exception as e:
            logger.warning(f"Env load skipped: {e}")
        
        # Initialize core systems
        self.authority_engine = None
        self.voice_system = None
        self.gs343_foundation = None
        self.phoenix_healer = None
        self.gui = None
        # Server discovery and registry
        self.discovery = ServerDiscovery(self.config)
        # Registry: name -> {'info': dict, 'process': subprocess.Popen|None}
        self.server_registry: Dict[str, Dict] = {}
        
        # System state
        self.authenticated = False
        self.running = False
        self.servers = {}
        
        logger.info("=" * 80)
        logger.info("🚀 MASTER LAUNCHER ULTIMATE - INITIALIZING")
        logger.info(f"Version: {self.version}")
        logger.info(f"Commander: {self.commander}")
        logger.info(f"Authority Level: {self.authority_level}")
        logger.info("=" * 80)
    
    def load_config(self) -> Dict:
        """Load configuration from YAML file"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    config = yaml.safe_load(f)
                logger.info(f"✅ Configuration loaded from {self.config_path}")
                return config
            else:
                logger.warning(f"⚠️  Configuration file not found: {self.config_path}")
                logger.info("   Using default configuration...")
                return self.get_default_config()
        except Exception as e:
            logger.error(f"❌ Error loading configuration: {e}")
            logger.info("   Using default configuration...")
            return self.get_default_config()
    
    def get_default_config(self) -> Dict:
        """Get default configuration"""
        return {
            'version': '1.0.0',
            'commander': 'Bobby Don McWilliams II',
            'authority_level': 11.0,
            'voice': {
                'enabled': True,
                'cache_all': True,
                'auto_delete': False
            },
            'authentication': {
                'voice_recognition': True,
                'facial_recognition': True,
                'emergency_bypass': True
            },
            'gs343': {
                'enabled': True,
                'error_templates': 45962
            },
            'phoenix': {
                'enabled': True,
                'neural_learning': True
            }
        }
    
    async def initialize_systems(self):
        """Initialize all core systems"""
        logger.info("🔧 Initializing core systems...")
        
        try:
            # Initialize Authority Engine
            logger.info("   📋 Initializing Authority Engine...")
            try:
                self.authority_engine = AuthorityEngine(self.config)
                logger.info("      ✅ Authority Engine initialized")
            except NameError:
                logger.warning("      ⚠️  Authority Engine not yet implemented")
            
            # Initialize Voice System
            if self.config.get('voice', {}).get('enabled', True):
                logger.info("   🎤 Initializing Voice System...")
                try:
                    self.voice_system = VoiceSystem(self.config)
                    logger.info("      ✅ Voice System initialized")
                except NameError:
                    logger.warning("      ⚠️  Voice System not yet implemented")
            
            # Initialize GS343 Foundation
            if self.config.get('gs343', {}).get('enabled', True):
                logger.info("   🛡️  Initializing GS343 Foundation...")
                try:
                    self.gs343_foundation = GS343Foundation(self.config)
                    logger.info("      ✅ GS343 Foundation initialized")
                except NameError:
                    logger.warning("      ⚠️  GS343 Foundation not yet implemented")
            
            # Initialize Phoenix Healer
            if self.config.get('phoenix', {}).get('enabled', True):
                logger.info("   🔥 Initializing Phoenix Auto-Healer...")
                try:
                    self.phoenix_healer = PhoenixHealer(self.config)
                    logger.info("      ✅ Phoenix Auto-Healer initialized")
                except NameError:
                    logger.warning("      ⚠️  Phoenix Auto-Healer not yet implemented")
            
            logger.info("✅ Core systems initialization complete")
            
        except Exception as e:
            logger.error(f"❌ Error initializing systems: {e}")
            raise
    
    async def authenticate(self) -> bool:
        """Authenticate Commander"""
        logger.info("🔐 Commander authentication required...")
        
        try:
            # For now, auto-approve Commander (until auth system is built)
            logger.info(f"   👤 Authenticating: {self.commander}")
            logger.info(f"   🎖️  Authority Level: {self.authority_level}")
            
            if self.authority_engine:
                self.authenticated = await authenticate_commander(
                    self.authority_engine,
                    self.commander
                )
            else:
                # Auto-approve for development
                logger.warning("   ⚠️  Authentication system not yet implemented")
                logger.info("   ✅ Auto-approved for Commander (dev mode)")
                self.authenticated = True
            
            if self.authenticated:
                logger.info("✅ Commander authenticated successfully")
                
                if self.voice_system:
                    await self.voice_system.speak(
                        "echo",
                        f"Welcome Commander {self.commander}. "
                        f"Authority Level {self.authority_level}. All systems operational.",
                        force_regenerate=True
                    )
            else:
                logger.error("❌ Authentication failed")
            
            return self.authenticated
            
        except Exception as e:
            logger.error(f"❌ Authentication error: {e}")
            return False
    
    async def start_gui(self):
        """Start the GUI interface"""
        logger.info("🖥️  Starting GUI interface...")
        
        try:
            from PyQt6.QtWidgets import QApplication
            
            app = QApplication(sys.argv)
            
            try:
                self.gui = MasterLauncherGUI(self.config)
                # Attach backend references
                try:
                    self.gui.set_launcher(self)
                except Exception as _e:
                    logger.debug(f"GUI launcher attach skipped: {_e}")
                # Wire core systems into the GUI so buttons can invoke live features
                try:
                    if self.authority_engine:
                        self.gui.set_authority_engine(self.authority_engine)
                except Exception as _e:
                    logger.debug(f"GUI authority engine attach skipped: {_e}")
                try:
                    if self.voice_system:
                        self.gui.set_voice_system(self.voice_system)
                except Exception as _e:
                    logger.debug(f"GUI voice system attach skipped: {_e}")
                try:
                    if self.gs343_foundation:
                        self.gui.set_gs343(self.gs343_foundation)
                except Exception as _e:
                    logger.debug(f"GUI GS343 attach skipped: {_e}")
                try:
                    if self.phoenix_healer:
                        self.gui.set_phoenix(self.phoenix_healer)
                except Exception as _e:
                    logger.debug(f"GUI Phoenix attach skipped: {_e}")
                self.gui.show()
                # Trigger initial server discovery/registry refresh for GUI population
                try:
                    import threading
                    threading.Thread(target=self.refresh_servers_gui, daemon=True).start()
                except Exception as _e:
                    logger.debug(f"Initial refresh_servers_gui skipped: {_e}")
            except NameError:
                logger.warning("⚠️  GUI not yet implemented")
                logger.info("   Master Launcher running in console mode")
                return
            
            logger.info("✅ GUI started successfully")
            
            # Run the Qt event loop
            sys.exit(app.exec())
            
        except ImportError as e:
            logger.error(f"❌ PyQt6 not installed: {e}")
            logger.info("   Install with: pip install PyQt6")
            logger.info("   Running in console mode...")
        except Exception as e:
            logger.error(f"❌ GUI error: {e}")
            logger.info("   Running in console mode...")
    
    def refresh_servers(self) -> Dict[str, Dict]:
        """Discover servers and update internal registry"""
        try:
            servers = self.discovery.discover_all_servers()
            # Restrict to consolidated GATEWAYS only
            gateways_only: Dict[str, Dict] = {}
            for name, info in servers.items():
                try:
                    p = str(info.get('path', '')).replace('\\', '/')
                    if '/servers/GATEWAYS/' in p:
                        gateways_only[name] = info
                except Exception:
                    continue
            servers = gateways_only
            # Preserve existing process handles while updating info
            new_registry: Dict[str, Dict] = {}
            for name, info in servers.items():
                existing = self.server_registry.get(name, {})
                proc = existing.get('process')
                new_registry[name] = {'info': info, 'process': proc}
            self.server_registry = new_registry
            logger.info(f"Server registry updated: {len(self.server_registry)} entries")
            return self.server_registry
        except Exception as e:
            logger.error(f"Refresh servers failed: {e}")
            return self.server_registry

    def _build_launch_command(self, info: Dict) -> Optional[List[str]]:
        """Construct launch command for a discovered server"""
        path = info.get('path')
        if not path:
            return None
        # Default: run the python file with current interpreter
        return [sys.executable, path]

    def launch_server(self, name: str) -> bool:
        """Launch a single server if not already running"""
        try:
            rec = self.server_registry.get(name)
            if not rec:
                logger.warning(f"Server not in registry: {name}")
                return False
            info = rec.get('info', {})
            proc = rec.get('process')

            # If we have a process and it's still running, skip
            if proc and proc.poll() is None:
                logger.info(f"Server already running: {name}")
                return True

            # If port is defined and already in-use, assume running externally
            port = info.get('port')
            if port and not self.discovery.is_port_available(port):
                logger.info(f"Detected running (port busy) for {name} on {port}")
                return True

            cmd = self._build_launch_command(info)
            if not cmd:
                logger.error(f"No launch command for {name}")
                return False

            cwd = str(Path(info.get('path')).parent) if info.get('path') else None
            logger.info(f"Launching {name}: {' '.join(cmd)} (cwd={cwd})")
            
            # Launch silently without console window on Windows
            import sys
            if sys.platform == 'win32':
                startupinfo = subprocess.STARTUPINFO()
                startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
                startupinfo.wShowWindow = subprocess.SW_HIDE
                p = subprocess.Popen(cmd, cwd=cwd, startupinfo=startupinfo, 
                                   creationflags=subprocess.CREATE_NO_WINDOW)
            else:
                p = subprocess.Popen(cmd, cwd=cwd)
            
            rec['process'] = p
            try:
                rec['start_time'] = datetime.now().isoformat(timespec="seconds")
            except Exception:
                rec['start_time'] = None
            return True
        except Exception as e:
            logger.error(f"Launch {name} failed: {e}")
            return False

    def stop_server(self, name: str) -> bool:
        """Stop a single server if we have a process handle"""
        try:
            rec = self.server_registry.get(name)
            if not rec:
                return False
            proc = rec.get('process')
            if proc and proc.poll() is None:
                logger.info(f"Stopping server: {name}")
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except Exception:
                    proc.kill()
                rec['process'] = None
                rec['start_time'] = None
                return True
            return False
        except Exception as e:
            logger.error(f"Stop {name} failed: {e}")
            return False

    def launch_all_servers(self) -> int:
        """Launch all discovered servers that are auto_start=True"""
        self.refresh_servers()
        total = len(self.server_registry)
        
        # Announce launch start
        if self.voice_system:
            try:
                import threading
                threading.Thread(
                    target=lambda: self.voice_system.speak_sync(
                        "c3po",
                        f"Attention Commander! Initiating launch sequence for {total} servers."
                    ),
                    daemon=True
                ).start()
            except Exception as e:
                logger.debug(f"Voice announcement failed: {e}")
        
        started = 0
        failed = 0
        for name, rec in self.server_registry.items():
            info = rec.get('info', {})
            if info.get('auto_start', True):
                if self.launch_server(name):
                    started += 1
                else:
                    failed += 1
        
        logger.info(f"Launch All complete. Started {started} servers.")
        
        # Announce results
        if self.voice_system:
            try:
                import threading
                if failed == 0:
                    threading.Thread(
                        target=lambda: self.voice_system.speak_sync(
                            "c3po",
                            f"Excellent news! All {started} servers launched successfully, Master McWilliams."
                        ),
                        daemon=True
                    ).start()
                else:
                    threading.Thread(
                        target=lambda: self.voice_system.speak_sync(
                            "c3po",
                            f"Oh dear! {started} servers started successfully, but {failed} failed to launch. Shall I investigate?"
                        ),
                        daemon=True
                    ).start()
            except Exception as e:
                logger.debug(f"Voice announcement failed: {e}")
        
        return started

    def stop_all_servers(self) -> int:
        """Stop all servers that were launched from this tool"""
        stopped = 0
        for name, rec in list(self.server_registry.items()):
            if self.stop_server(name):
                stopped += 1
        logger.info(f"Stop All complete. Stopped {stopped} servers.")
        return stopped

    def refresh_servers_gui(self) -> None:
        """Convenience wrapper to refresh and log stats (for GUI thread)"""
        reg = self.refresh_servers()
        logger.info(f"Refreshed {len(reg)} servers for GUI display")

    def get_registry_snapshot(self) -> Dict[str, Dict]:
        """Return a shallow snapshot of the server registry for GUI consumption"""
        try:
            snap: Dict[str, Dict] = {}
            for name, rec in self.server_registry.items():
                info = rec.get('info', {})
                proc = rec.get('process')
                snap[name] = {
                    'name': name,
                    'type': info.get('type'),
                    'port': info.get('port'),
                    'path': info.get('path'),
                    'running': bool(proc and proc.poll() is None),
                    'pid': (proc.pid if proc and proc.poll() is None else None),
                    'start_time': rec.get('start_time')
                }
            return snap
        except Exception as e:
            logger.error(f"get_registry_snapshot failed: {e}")
            return {}

    async def run(self):
        """Main run loop"""
        try:
            # Initialize systems
            await self.initialize_systems()
            
            # Authenticate Commander
            if not await self.authenticate():
                logger.error("❌ Authentication required. Exiting.")
                return
            
            self.running = True
            self.launch_all_servers()
            asyncio.create_task(self.monitor_servers())
            
            # Start GUI
            await self.start_gui()
            
        except KeyboardInterrupt:
            logger.info("\n⚠️  Shutdown requested by Commander")
            await self.shutdown()
        except Exception as e:
            logger.error(f"❌ Fatal error: {e}")
            await self.shutdown()
    
    async def shutdown(self):
        """Shutdown all systems gracefully"""
        logger.info("🛑 Shutting down Master Launcher Ultimate...")
        
        self.running = False
        
        if self.voice_system:
            await self.voice_system.speak(
                "echo",
                "Master Launcher shutting down. All servers remain operational. "
                "Goodbye Commander."
            )
        
        logger.info("✅ Shutdown complete")
        logger.info("=" * 80)

    async def monitor_servers(self):
        while self.running:
            for name in list(self.server_registry.keys()):
                rec = self.server_registry.get(name)
                if rec and rec.get('info', {}).get('auto_start', True):
                    proc = rec.get('process')
                    if proc and proc.poll() is not None:
                        logger.warning(f"Restarting crashed server: {name}")
                        self.launch_server(name)
            await asyncio.sleep(30)  # Check every 30 seconds

    async def test_gateways(self):
        self.launch_all_servers()
        await asyncio.sleep(10)  # Increased sleep to allow more time for startup
        running_count = 0
        for name, rec in self.server_registry.items():
            proc = rec.get('process')
            is_running = proc and proc.poll() is None
            status = "running" if is_running else "not running"
            logger.info(f"Gateway {name}: {status}")
            if is_running:
                running_count += 1
        logger.info(f"Test: {running_count}/{len(self.server_registry)} gateways running")
        if running_count == len(self.server_registry):
            logger.info("All gateways launched successfully")
        else:
            logger.warning(f"Only {running_count} gateways launched")

def main():
    """Main entry point"""
    print("╔" + "═" * 78 + "╗")
    print("║" + " " * 78 + "║")
    print("║" + "  🚀 MASTER LAUNCHER ULTIMATE - v1.0.0".center(78) + "║")
    print("║" + "  Commander Bobby Don McWilliams II".center(78) + "║")
    print("║" + "  Authority Level 11.0 - The Sovereign Architect".center(78) + "║")
    print("║" + " " * 78 + "║")
    print("╚" + "═" * 78 + "╝")
    print()
    
    # Create and run launcher
    launcher = MasterLauncherUltimate()
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--test-gateways', action='store_true')
    args = parser.parse_args()
    
    if args.test_gateways:
        asyncio.run(launcher.test_gateways())
        sys.exit(0)
    
    # Run async event loop
    try:
        asyncio.run(launcher.run())
    except KeyboardInterrupt:
        print("\n⚠️  Interrupted by user")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
