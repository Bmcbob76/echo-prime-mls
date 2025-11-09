"""
MCP Bridge - Model Context Protocol Integration
Connects Master Launcher to Claude Desktop and GitHub Copilot

Authority Level: 11.0
Commander Bobby Don McWilliams II
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import socket
import subprocess
import psutil

logger = logging.getLogger(__name__)

class MCPBridge:
    """MCP Server for Claude Desktop and Copilot integration"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.host = config.get('mcp_host', 'localhost')
        self.port = config.get('mcp_port', 5000)
        self.server = None
        self.clients = []
        self.running = False
        
        # References to other systems
        self.health_monitor = None
        self.server_manager = None
        self.crystal_memory = None
        self.token_efficiency = None
        
        logger.info("MCP Bridge initialized")
    
    def set_system_references(self, health_monitor=None, server_manager=None,
                            crystal_memory=None, token_efficiency=None):
        """Set references to other Master Launcher systems"""
        self.health_monitor = health_monitor
        self.server_manager = server_manager
        self.crystal_memory = crystal_memory
        self.token_efficiency = token_efficiency
        logger.info("System references configured")
    
    async def start_server(self):
        """Start MCP server"""
        try:
            self.server = await asyncio.start_server(
                self.handle_client,
                self.host,
                self.port
            )
            
            addr = self.server.sockets[0].getsockname()
            self.running = True
            
            logger.info(f"✅ MCP Bridge running on {addr[0]}:{addr[1]}")
            
            async with self.server:
                await self.server.serve_forever()
                
        except Exception as e:
            logger.error(f"❌ MCP Bridge failed to start: {e}")
            self.running = False
    
    async def handle_client(self, reader, writer):
        """Handle incoming MCP client connections"""
        addr = writer.get_extra_info('peername')
        logger.info(f"🔗 New MCP client connected from {addr}")
        
        client_info = {
            'address': addr,
            'connected_at': datetime.now(),
            'reader': reader,
            'writer': writer
        }
        
        self.clients.append(client_info)
        
        try:
            while self.running:
                # Read request
                data = await reader.read(8192)
                if not data:
                    break
                
                # Parse and handle request
                try:
                    request = json.loads(data.decode())
                    response = await self.process_request(request)
                    
                    # Send response
                    writer.write(json.dumps(response).encode())
                    await writer.drain()
                    
                except json.JSONDecodeError:
                    error_response = self.create_error_response("Invalid JSON")
                    writer.write(json.dumps(error_response).encode())
                    await writer.drain()
                    
        except Exception as e:
            logger.error(f"❌ Client handler error: {e}")
        finally:
            logger.info(f"🔌 MCP client disconnected from {addr}")
            self.clients.remove(client_info)
            writer.close()
            await writer.wait_closed()
    
    async def process_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Process MCP request and return response"""
        command = request.get('command', '')
        params = request.get('params', {})
        
        logger.info(f"📥 MCP Request: {command}")
        
        try:
            # Route to appropriate handler
            if command == 'get_status':
                return await self.get_system_status()
            elif command == 'get_servers':
                return await self.get_servers_info()
            elif command == 'get_health':
                return await self.get_health_info()
            elif command == 'control_server':
                return await self.control_server(params)
            elif command == 'get_diagnostics':
                return await self.get_diagnostics()
            elif command == 'search_crystals':
                return await self.search_crystals(params)
            elif command == 'get_token_usage':
                return await self.get_token_usage()
            elif command == 'get_quarantine':
                return await self.get_quarantine_info()
            elif command == 'get_backups':
                return await self.get_backup_info()
            else:
                return self.create_error_response(f"Unknown command: {command}")
                
        except Exception as e:
            logger.error(f"❌ Request processing error: {e}")
            return self.create_error_response(str(e))
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get overall Master Launcher status"""
        status = {
            'success': True,
            'command': 'get_status',
            'data': {
                'master_launcher': 'operational',
                'timestamp': datetime.now().isoformat(),
                'systems': {
                    'authentication': True,
                    'voice': True,
                    'gs343': True,
                    'phoenix': True,
                    'health_monitor': self.health_monitor is not None,
                    'server_manager': self.server_manager is not None,
                    'crystal_memory': self.crystal_memory is not None,
                    'token_efficiency': self.token_efficiency is not None,
                    'mcp_bridge': True
                },
                'mcp_clients': len(self.clients),
                'uptime': self.get_uptime()
            }
        }
        return status
    
    async def get_servers_info(self) -> Dict[str, Any]:
        """Get information about all managed servers"""
        servers = []
        
        if self.server_manager:
            for server_name, server_info in self.server_manager.servers.items():
                servers.append({
                    'name': server_name,
                    'status': server_info.get('status', 'unknown'),
                    'port': server_info.get('port', 0),
                    'process_id': server_info.get('process_id'),
                    'start_time': server_info.get('start_time'),
                    'restart_count': server_info.get('restart_count', 0)
                })
        
        return {
            'success': True,
            'command': 'get_servers',
            'data': {
                'servers': servers,
                'total': len(servers),
                'running': sum(1 for s in servers if s['status'] == 'running')
            }
        }
    
    async def get_health_info(self) -> Dict[str, Any]:
        """Get health monitoring data"""
        health_data = {}
        
        if self.health_monitor:
            health_data = {
                'last_check': self.health_monitor.last_check_time,
                'next_check': self.health_monitor.next_check_time,
                'servers_healthy': self.health_monitor.healthy_servers,
                'servers_unhealthy': self.health_monitor.unhealthy_servers,
                'total_checks': self.health_monitor.total_checks,
                'healing_attempts': self.health_monitor.healing_attempts,
                'successful_heals': self.health_monitor.successful_heals
            }
        
        return {
            'success': True,
            'command': 'get_health',
            'data': health_data
        }
    
    async def control_server(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Control server operations (start/stop/restart)"""
        server_name = params.get('server')
        action = params.get('action')
        
        if not server_name or not action:
            return self.create_error_response("Missing server or action parameter")
        
        if not self.server_manager:
            return self.create_error_response("Server manager not available")
        
        try:
            if action == 'start':
                result = await self.server_manager.start_server(server_name)
            elif action == 'stop':
                result = await self.server_manager.stop_server(server_name)
            elif action == 'restart':
                result = await self.server_manager.restart_server(server_name)
            else:
                return self.create_error_response(f"Unknown action: {action}")
            
            return {
                'success': True,
                'command': 'control_server',
                'data': {
                    'server': server_name,
                    'action': action,
                    'result': result
                }
            }
            
        except Exception as e:
            return self.create_error_response(f"Server control failed: {e}")
    
    async def get_diagnostics(self) -> Dict[str, Any]:
        """Get comprehensive diagnostic information"""
        diagnostics = {
            'system': {
                'cpu_percent': psutil.cpu_percent(interval=1),
                'memory': dict(psutil.virtual_memory()._asdict()),
                'disk': dict(psutil.disk_usage('/')._asdict()),
                'processes': len(psutil.pids())
            },
            'master_launcher': {
                'uptime': self.get_uptime(),
                'mcp_clients': len(self.clients),
                'systems_active': sum(1 for _ in [
                    self.health_monitor,
                    self.server_manager,
                    self.crystal_memory,
                    self.token_efficiency
                ] if _ is not None)
            }
        }
        
        return {
            'success': True,
            'command': 'get_diagnostics',
            'data': diagnostics
        }
    
    async def search_crystals(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search crystal memory"""
        query = params.get('query', '')
        
        if not self.crystal_memory:
            return self.create_error_response("Crystal memory not available")
        
        results = self.crystal_memory.search(query, top_k=params.get('limit', 5))
        
        return {
            'success': True,
            'command': 'search_crystals',
            'data': {
                'query': query,
                'results': results,
                'total_crystals': len(self.crystal_memory.crystals)
            }
        }
    
    async def get_token_usage(self) -> Dict[str, Any]:
        """Get token efficiency data"""
        if not self.token_efficiency:
            return self.create_error_response("Token efficiency not available")
        
        usage_data = {
            'total_tokens_used': self.token_efficiency.total_tokens_used,
            'total_tokens_saved': self.token_efficiency.total_tokens_saved,
            'efficiency_score': self.token_efficiency.calculate_efficiency(),
            'operations_count': len(self.token_efficiency.operations)
        }
        
        return {
            'success': True,
            'command': 'get_token_usage',
            'data': usage_data
        }
    
    async def get_quarantine_info(self) -> Dict[str, Any]:
        """Get quarantine manager data"""
        # This would integrate with quarantine manager when available
        return {
            'success': True,
            'command': 'get_quarantine',
            'data': {
                'quarantined_servers': [],
                'message': 'Quarantine manager integration pending'
            }
        }
    
    async def get_backup_info(self) -> Dict[str, Any]:
        """Get backup manager data"""
        # This would integrate with backup manager when available
        return {
            'success': True,
            'command': 'get_backups',
            'data': {
                'recent_backups': [],
                'message': 'Backup manager integration pending'
            }
        }
    
    def create_error_response(self, error: str) -> Dict[str, Any]:
        """Create standardized error response"""
        return {
            'success': False,
            'error': error,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_uptime(self) -> str:
        """Calculate Master Launcher uptime"""
        # This would track actual uptime
        return "calculating..."
    
    async def broadcast_event(self, event_type: str, data: Dict[str, Any]):
        """Broadcast event to all connected MCP clients"""
        message = {
            'type': 'event',
            'event_type': event_type,
            'data': data,
            'timestamp': datetime.now().isoformat()
        }
        
        for client in self.clients:
            try:
                writer = client['writer']
                writer.write(json.dumps(message).encode())
                await writer.drain()
            except Exception as e:
                logger.error(f"❌ Failed to broadcast to client: {e}")
    
    async def stop_server(self):
        """Stop MCP server"""
        self.running = False
        
        # Close all client connections
        for client in self.clients[:]:
            try:
                writer = client['writer']
                writer.close()
                await writer.wait_closed()
            except Exception as e:
                logger.error(f"Error closing client: {e}")
        
        # Stop server
        if self.server:
            self.server.close()
            await self.server.wait_closed()
        
        logger.info("🛑 MCP Bridge stopped")


# GitHub Copilot Integration
class CopilotIntegration:
    """GitHub Copilot integration for Master Launcher"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.enabled = config.get('copilot_enabled', False)
        logger.info(f"Copilot Integration: {'Enabled' if self.enabled else 'Disabled'}")
    
    async def send_context(self, context: Dict[str, Any]):
        """Send context to Copilot"""
        if not self.enabled:
            return
        
        # Copilot context integration
        logger.info("📤 Sending context to Copilot")
        # Implementation pending Copilot API access
    
    async def get_suggestions(self, code: str) -> List[str]:
        """Get code suggestions from Copilot"""
        if not self.enabled:
            return []
        
        # Copilot suggestion integration
        logger.info("💡 Requesting Copilot suggestions")
        # Implementation pending Copilot API access
        return []


if __name__ == "__main__":
    # Test MCP Bridge
    config = {
        'mcp_host': 'localhost',
        'mcp_port': 5000
    }
    
    bridge = MCPBridge(config)
    asyncio.run(bridge.start_server())
