"""
Hardware Monitoring System
Real-time CPU, GPU, RAM, Disk, Network tracking

Authority Level: 11.0
Commander Bobby Don McWilliams II
"""

import psutil
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
import json
import time

logger = logging.getLogger(__name__)

class HardwareMonitor:
    """Monitor system hardware resources"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.monitoring_interval = config.get('hardware_interval', 5)  # seconds
        self.history_size = config.get('hardware_history', 100)  # data points
        
        # Data storage
        self.cpu_history = []
        self.memory_history = []
        self.disk_history = []
        self.network_history = []
        self.gpu_history = []
        
        # Thresholds for alerts
        self.cpu_threshold = config.get('cpu_alert_threshold', 90)
        self.memory_threshold = config.get('memory_alert_threshold', 90)
        self.disk_threshold = config.get('disk_alert_threshold', 90)
        
        # GPU support
        self.gpu_available = False
        self.gpu_lib = None
        self._init_gpu_monitoring()
        
        self.running = False
        self.last_check = None
        
        logger.info("Hardware Monitor initialized")
    
    def _init_gpu_monitoring(self):
        """Initialize GPU monitoring if available"""
        try:
            # Try importing GPUtil for NVIDIA GPU monitoring
            import GPUtil
            self.gpu_lib = GPUtil
            self.gpu_available = True
            logger.info("✅ GPU monitoring enabled (NVIDIA)")
        except ImportError:
            logger.warning("⚠️ GPU monitoring unavailable (GPUtil not installed)")
    
    def get_cpu_info(self) -> Dict[str, Any]:
        """Get current CPU information"""
        try:
            cpu_percent = psutil.cpu_percent(interval=1, percpu=False)
            cpu_per_core = psutil.cpu_percent(interval=1, percpu=True)
            cpu_freq = psutil.cpu_freq()
            cpu_count = psutil.cpu_count()
            
            info = {
                'percent': cpu_percent,
                'per_core': cpu_per_core,
                'frequency': {
                    'current': cpu_freq.current if cpu_freq else 0,
                    'min': cpu_freq.min if cpu_freq else 0,
                    'max': cpu_freq.max if cpu_freq else 0
                },
                'count': {
                    'physical': psutil.cpu_count(logical=False),
                    'logical': cpu_count
                },
                'timestamp': datetime.now().isoformat(),
                'alert': cpu_percent >= self.cpu_threshold
            }
            
            # Add to history
            self.cpu_history.append(info)
            if len(self.cpu_history) > self.history_size:
                self.cpu_history.pop(0)
            
            return info
            
        except Exception as e:
            logger.error(f"❌ CPU monitoring error: {e}")
            return {}
    
    def get_memory_info(self) -> Dict[str, Any]:
        """Get current memory information"""
        try:
            mem = psutil.virtual_memory()
            swap = psutil.swap_memory()
            
            info = {
                'virtual': {
                    'total': mem.total,
                    'available': mem.available,
                    'used': mem.used,
                    'percent': mem.percent,
                    'free': mem.free
                },
                'swap': {
                    'total': swap.total,
                    'used': swap.used,
                    'free': swap.free,
                    'percent': swap.percent
                },
                'timestamp': datetime.now().isoformat(),
                'alert': mem.percent >= self.memory_threshold
            }
            
            self.memory_history.append(info)
            if len(self.memory_history) > self.history_size:
                self.memory_history.pop(0)
            
            return info
            
        except Exception as e:
            logger.error(f"❌ Memory monitoring error: {e}")
            return {}
    
    def get_disk_info(self) -> Dict[str, Any]:
        """Get current disk information"""
        try:
            partitions = psutil.disk_partitions()
            disk_info = []
            
            for partition in partitions:
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    disk_info.append({
                        'device': partition.device,
                        'mountpoint': partition.mountpoint,
                        'fstype': partition.fstype,
                        'total': usage.total,
                        'used': usage.used,
                        'free': usage.free,
                        'percent': usage.percent,
                        'alert': usage.percent >= self.disk_threshold
                    })
                except PermissionError:
                    continue
            
            io_counters = psutil.disk_io_counters()
            info = {
                'partitions': disk_info,
                'io': {
                    'read_bytes': io_counters.read_bytes,
                    'write_bytes': io_counters.write_bytes,
                    'read_count': io_counters.read_count,
                    'write_count': io_counters.write_count
                } if io_counters else {},
                'timestamp': datetime.now().isoformat()
            }
            
            self.disk_history.append(info)
            if len(self.disk_history) > self.history_size:
                self.disk_history.pop(0)
            
            return info
            
        except Exception as e:
            logger.error(f"❌ Disk monitoring error: {e}")
            return {}
    
    def get_network_info(self) -> Dict[str, Any]:
        """Get current network information"""
        try:
            net_io = psutil.net_io_counters()
            net_connections = len(psutil.net_connections())
            
            info = {
                'bytes_sent': net_io.bytes_sent,
                'bytes_recv': net_io.bytes_recv,
                'packets_sent': net_io.packets_sent,
                'packets_recv': net_io.packets_recv,
                'errors_in': net_io.errin,
                'errors_out': net_io.errout,
                'drops_in': net_io.dropin,
                'drops_out': net_io.dropout,
                'connections': net_connections,
                'timestamp': datetime.now().isoformat()
            }
            
            self.network_history.append(info)
            if len(self.network_history) > self.history_size:
                self.network_history.pop(0)
            
            return info
            
        except Exception as e:
            logger.error(f"❌ Network monitoring error: {e}")
            return {}
    
    def get_gpu_info(self) -> Dict[str, Any]:
        """Get current GPU information (NVIDIA only)"""
        if not self.gpu_available or not self.gpu_lib:
            return {
                'available': False,
                'message': 'GPU monitoring not available'
            }
        
        try:
            gpus = self.gpu_lib.getGPUs()
            gpu_info = []
            
            for gpu in gpus:
                gpu_info.append({
                    'id': gpu.id,
                    'name': gpu.name,
                    'load': gpu.load * 100,  # Convert to percentage
                    'memory_used': gpu.memoryUsed,
                    'memory_total': gpu.memoryTotal,
                    'memory_percent': (gpu.memoryUsed / gpu.memoryTotal) * 100,
                    'temperature': gpu.temperature
                })
            
            info = {
                'available': True,
                'gpus': gpu_info,
                'count': len(gpu_info),
                'timestamp': datetime.now().isoformat()
            }
            
            self.gpu_history.append(info)
            if len(self.gpu_history) > self.history_size:
                self.gpu_history.pop(0)
            
            return info
            
        except Exception as e:
            logger.error(f"❌ GPU monitoring error: {e}")
            return {'available': False, 'error': str(e)}
    
    def get_complete_status(self) -> Dict[str, Any]:
        """Get complete hardware status"""
        self.last_check = datetime.now()
        
        status = {
            'cpu': self.get_cpu_info(),
            'memory': self.get_memory_info(),
            'disk': self.get_disk_info(),
            'network': self.get_network_info(),
            'gpu': self.get_gpu_info(),
            'timestamp': self.last_check.isoformat()
        }
        
        return status
    
    def check_alerts(self) -> List[Dict[str, Any]]:
        """Check for hardware alerts"""
        alerts = []
        
        status = self.get_complete_status()
        
        # CPU alerts
        if status['cpu'].get('alert'):
            alerts.append({
                'type': 'cpu',
                'severity': 'warning',
                'message': f"CPU usage at {status['cpu']['percent']}%",
                'threshold': self.cpu_threshold
            })
        
        # Memory alerts
        if status['memory'].get('alert'):
            alerts.append({
                'type': 'memory',
                'severity': 'warning',
                'message': f"Memory usage at {status['memory']['virtual']['percent']}%",
                'threshold': self.memory_threshold
            })
        
        # Disk alerts
        for partition in status['disk'].get('partitions', []):
            if partition.get('alert'):
                alerts.append({
                    'type': 'disk',
                    'severity': 'warning',
                    'message': f"Disk {partition['mountpoint']} at {partition['percent']}%",
                    'threshold': self.disk_threshold
                })
        
        return alerts
    
    def get_summary(self) -> Dict[str, Any]:
        """Get hardware summary"""
        status = self.get_complete_status()
        
        summary = {
            'cpu': {
                'percent': status['cpu'].get('percent', 0),
                'cores': status['cpu']['count']['logical']
            },
            'memory': {
                'percent': status['memory']['virtual']['percent'],
                'used_gb': status['memory']['virtual']['used'] / (1024**3),
                'total_gb': status['memory']['virtual']['total'] / (1024**3)
            },
            'disk': {
                'total_gb': sum(p['total'] for p in status['disk']['partitions']) / (1024**3),
                'used_gb': sum(p['used'] for p in status['disk']['partitions']) / (1024**3),
                'free_gb': sum(p['free'] for p in status['disk']['partitions']) / (1024**3)
            },
            'gpu': {
                'available': status['gpu']['available'],
                'count': status['gpu'].get('count', 0)
            },
            'alerts': len(self.check_alerts()),
            'timestamp': datetime.now().isoformat()
        }
        
        return summary
    
    def get_history(self, component: str, limit: int = 10) -> List[Dict[str, Any]]:
        """Get history for specific component"""
        histories = {
            'cpu': self.cpu_history,
            'memory': self.memory_history,
            'disk': self.disk_history,
            'network': self.network_history,
            'gpu': self.gpu_history
        }
        
        history = histories.get(component, [])
        return history[-limit:] if len(history) > limit else history
    
    async def monitor_loop(self):
        """Continuous monitoring loop"""
        self.running = True
        logger.info("🔍 Hardware monitoring started")
        
        while self.running:
            try:
                self.get_complete_status()
                alerts = self.check_alerts()
                
                if alerts:
                    for alert in alerts:
                        logger.warning(f"⚠️ Hardware Alert: {alert['message']}")
                
                await asyncio.sleep(self.monitoring_interval)
                
            except Exception as e:
                logger.error(f"❌ Monitoring loop error: {e}")
                await asyncio.sleep(self.monitoring_interval)
        
        logger.info("🛑 Hardware monitoring stopped")
    
    def stop(self):
        """Stop monitoring"""
        self.running = False


if __name__ == "__main__":
    # Test hardware monitor
    import asyncio
    
    config = {
        'hardware_interval': 5,
        'cpu_alert_threshold': 80,
        'memory_alert_threshold': 80
    }
    
    monitor = HardwareMonitor(config)
    print("Hardware Status:")
    print(json.dumps(monitor.get_summary(), indent=2))
