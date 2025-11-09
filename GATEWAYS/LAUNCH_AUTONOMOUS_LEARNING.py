#!/usr/bin/env python3
"""
AUTONOMOUS LEARNING SYSTEM - 24/7 LAUNCHER
Runs both harvesters and trainers continuously to make ECHO smarter

Process Management:
- Launches autonomous_harvester_daemon.py
- Launches autonomous_trainer_daemon.py
- Monitors health
- Auto-restart on failure
- Graceful shutdown
"""

import asyncio
import logging
import subprocess
from pathlib import Path
from datetime import datetime
import sys

CURRENT_FILE = Path(__file__).resolve()
GATEWAYS_DIR = CURRENT_FILE.parent
MLS_ROOT = CURRENT_FILE.parents[1]

PYTHON_EXE = Path("H:/Tools/python.exe")

log_dir = MLS_ROOT / "logs"
log_dir.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - AUTONOMOUS_LEARNING - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_dir / "autonomous_learning_system.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger("AUTONOMOUS_LEARNING")

class AutonomousLearningSystem:
    def __init__(self):
        self.harvester_process = None
        self.trainer_process = None
        self.running = False
        
    def start_harvester(self):
        """Launch harvester daemon"""
        try:
            script = GATEWAYS_DIR / "autonomous_harvester_daemon.py"
            self.harvester_process = subprocess.Popen(
                [str(PYTHON_EXE), str(script)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            logger.info(f"✅ Harvester daemon started (PID: {self.harvester_process.pid})")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to start harvester: {e}")
            return False
    
    def start_trainer(self):
        """Launch trainer daemon"""
        try:
            script = GATEWAYS_DIR / "autonomous_trainer_daemon.py"
            self.trainer_process = subprocess.Popen(
                [str(PYTHON_EXE), str(script)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            logger.info(f"✅ Trainer daemon started (PID: {self.trainer_process.pid})")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to start trainer: {e}")
            return False
    
    def check_health(self):
        """Check if processes are running"""
        harvester_alive = self.harvester_process and self.harvester_process.poll() is None
        trainer_alive = self.trainer_process and self.trainer_process.poll() is None
        return harvester_alive, trainer_alive
    
    async def monitor_loop(self):
        """Monitor and restart daemons if needed"""
        self.running = True
        logger.info("🎖️ AUTONOMOUS LEARNING SYSTEM - 24/7 ACTIVE")
        logger.info("=" * 60)
        
        # Start both daemons
        self.start_harvester()
        await asyncio.sleep(2)
        self.start_trainer()
        
        check_interval = 60  # Check every minute
        
        while self.running:
            try:
                harvester_alive, trainer_alive = self.check_health()
                
                # Auto-restart if crashed
                if not harvester_alive:
                    logger.warning("⚠️ Harvester daemon crashed - restarting...")
                    self.start_harvester()
                
                if not trainer_alive:
                    logger.warning("⚠️ Trainer daemon crashed - restarting...")
                    self.start_trainer()
                
                if harvester_alive and trainer_alive:
                    logger.info("💚 All systems operational")
                
                await asyncio.sleep(check_interval)
                
            except KeyboardInterrupt:
                logger.info("🛑 Shutdown signal received")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Monitor error: {e}")
                await asyncio.sleep(10)
        
        # Cleanup
        logger.info("🔄 Shutting down daemons...")
        if self.harvester_process:
            self.harvester_process.terminate()
        if self.trainer_process:
            self.trainer_process.terminate()
        
        logger.info("✅ Autonomous Learning System shutdown complete")

async def main():
    system = AutonomousLearningSystem()
    await system.monitor_loop()

if __name__ == "__main__":
    try:
        print("🚀 ECHO AUTONOMOUS LEARNING SYSTEM")
        print("=" * 60)
        print("Making ECHO smarter 24/7...")
        print("Press Ctrl+C to stop")
        print("=" * 60)
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n✅ System stopped by user")
