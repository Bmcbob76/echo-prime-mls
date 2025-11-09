"""
Network Guardian Integration
Connects Master Launcher with existing Network Guardian server

Authority Level: 11.0
Commander Bobby Don McWilliams II
"""

import asyncio
import logging
import json
try:
    import aiohttp  # type: ignore
    AIOHTTP_AVAILABLE = True
except Exception:
    aiohttp = None  # type: ignore
    AIOHTTP_AVAILABLE = False
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class NetworkGuardianIntegration:
    """Integration with Network Guardian security system"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.guardian_host = config.get('network_guardian_host', 'localhost')
        self.guardian_port = config.get('network_guardian_port', 8000)
        self.guardian_url = f"http://{self.guardian_host}:{self.guardian_port}"
        
        self.connected = False
        self.last_sync = None
        self.session = None
        
        logger.info(f"Network Guardian Integration initialized ({self.guardian_url})")
    
    async def connect(self) -> bool:
        """Connect to Network Guardian"""
        if not AIOHTTP_AVAILABLE:
            logger.warning("aiohttp not available; Network Guardian integration in offline mode")
            self.connected = False
            return False
        try:
            self.session = aiohttp.ClientSession()
            
            # Test connection
            async with self.session.get(f"{self.guardian_url}/health") as response:
                if response.status == 200:
                    self.connected = True
                    logger.info("✅ Connected to Network Guardian")
                    return True
                else:
                    logger.warning(f"⚠️ Network Guardian responded with status {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Failed to connect to Network Guardian: {e}")
            self.connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from Network Guardian"""
        if self.session:
            await self.session.close()
            self.session = None
        self.connected = False
        logger.info("🔌 Disconnected from Network Guardian")
    
    async def get_security_status(self) -> Dict[str, Any]:
        """Get current security status from Network Guardian"""
        if not self.connected or not self.session:
            return {'error': 'Not connected to Network Guardian'}
        
        try:
            async with self.session.get(f"{self.guardian_url}/api/status") as response:
                if response.status == 200:
                    data = await response.json()
                    return data
                else:
                    return {'error': f'Status code: {response.status}'}
                    
        except Exception as e:
            logger.error(f"❌ Failed to get security status: {e}")
            return {'error': str(e)}
    
    async def get_threat_alerts(self) -> List[Dict[str, Any]]:
        """Get active threat alerts"""
        if not self.connected or not self.session:
            return []
        
        try:
            async with self.session.get(f"{self.guardian_url}/api/threats") as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('alerts', [])
                else:
                    return []
                    
        except Exception as e:
            logger.error(f"❌ Failed to get threat alerts: {e}")
            return []
    
    async def get_blocked_ips(self) -> List[str]:
        """Get list of blocked IP addresses"""
        if not self.connected or not self.session:
            return []
        
        try:
            async with self.session.get(f"{self.guardian_url}/api/blocked") as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('blocked_ips', [])
                else:
                    return []
                    
        except Exception as e:
            logger.error(f"❌ Failed to get blocked IPs: {e}")
            return []
    
    async def get_traffic_stats(self) -> Dict[str, Any]:
        """Get network traffic statistics"""
        if not self.connected or not self.session:
            return {}
        
        try:
            async with self.session.get(f"{self.guardian_url}/api/traffic") as response:
                if response.status == 200:
                    data = await response.json()
                    return data
                else:
                    return {}
                    
        except Exception as e:
            logger.error(f"❌ Failed to get traffic stats: {e}")
            return {}
    
    async def block_ip(self, ip_address: str, reason: str = "") -> bool:
        """Block an IP address"""
        if not self.connected or not self.session:
            return False
        
        try:
            payload = {
                'ip': ip_address,
                'reason': reason,
                'timestamp': datetime.now().isoformat()
            }
            
            async with self.session.post(
                f"{self.guardian_url}/api/block",
                json=payload
            ) as response:
                if response.status == 200:
                    logger.info(f"🛡️ Blocked IP: {ip_address}")
                    return True
                else:
                    logger.warning(f"⚠️ Failed to block IP: {response.status}")
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Failed to block IP: {e}")
            return False
    
    async def unblock_ip(self, ip_address: str) -> bool:
        """Unblock an IP address"""
        if not self.connected or not self.session:
            return False
        
        try:
            payload = {'ip': ip_address}
            
            async with self.session.post(
                f"{self.guardian_url}/api/unblock",
                json=payload
            ) as response:
                if response.status == 200:
                    logger.info(f"✅ Unblocked IP: {ip_address}")
                    return True
                else:
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Failed to unblock IP: {e}")
            return False
    
    async def get_firewall_rules(self) -> List[Dict[str, Any]]:
        """Get current firewall rules"""
        if not self.connected or not self.session:
            return []
        
        try:
            async with self.session.get(f"{self.guardian_url}/api/rules") as response:
                if response.status == 200:
                    data = await response.json()
                    return data.get('rules', [])
                else:
                    return []
                    
        except Exception as e:
            logger.error(f"❌ Failed to get firewall rules: {e}")
            return []
    
    async def add_firewall_rule(self, rule: Dict[str, Any]) -> bool:
        """Add a new firewall rule"""
        if not self.connected or not self.session:
            return False
        
        try:
            async with self.session.post(
                f"{self.guardian_url}/api/rules",
                json=rule
            ) as response:
                if response.status == 200:
                    logger.info(f"✅ Added firewall rule: {rule.get('name', 'unnamed')}")
                    return True
                else:
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Failed to add firewall rule: {e}")
            return False
    
    async def sync_with_master_launcher(self, server_info: Dict[str, Any]) -> bool:
        """Sync Master Launcher server info with Network Guardian"""
        if not self.connected or not self.session:
            return False
        
        try:
            payload = {
                'source': 'master_launcher',
                'servers': server_info,
                'timestamp': datetime.now().isoformat()
            }
            
            async with self.session.post(
                f"{self.guardian_url}/api/sync",
                json=payload
            ) as response:
                if response.status == 200:
                    self.last_sync = datetime.now()
                    logger.info("✅ Synced with Network Guardian")
                    return True
                else:
                    return False
                    
        except Exception as e:
            logger.error(f"❌ Failed to sync with Network Guardian: {e}")
            return False
    
    async def get_security_report(self) -> Dict[str, Any]:
        """Get comprehensive security report"""
        report = {
            'connected': self.connected,
            'last_sync': self.last_sync.isoformat() if self.last_sync else None,
            'status': await self.get_security_status(),
            'threats': await self.get_threat_alerts(),
            'blocked_ips': await self.get_blocked_ips(),
            'traffic': await self.get_traffic_stats(),
            'firewall_rules': await self.get_firewall_rules(),
            'timestamp': datetime.now().isoformat()
        }
        
        return report
    
    async def monitor_loop(self):
        """Continuous monitoring and sync loop"""
        logger.info("🔍 Network Guardian monitoring started")
        
        while self.connected:
            try:
                # Check for threats
                threats = await self.get_threat_alerts()
                if threats:
                    logger.warning(f"⚠️ {len(threats)} active threats detected")
                
                # Wait before next check
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"❌ Monitoring error: {e}")
                await asyncio.sleep(60)
        
        logger.info("🛑 Network Guardian monitoring stopped")


if __name__ == "__main__":
    # Test Network Guardian integration
    config = {
        'network_guardian_host': 'localhost',
        'network_guardian_port': 8000
    }
    
    async def test():
        ng = NetworkGuardianIntegration(config)
        connected = await ng.connect()
        
        if connected:
            report = await ng.get_security_report()
            print(json.dumps(report, indent=2))
            await ng.disconnect()
    
    asyncio.run(test())
