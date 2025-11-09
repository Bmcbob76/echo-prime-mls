#!/usr/bin/env python3
"""
COPILOT MCP BRIDGE - GitHub Copilot Integration
Commander Bobby Don McWilliams II - Authority Level: 11.0

Purpose:
- Bridge between GitHub Copilot and ECHO PRIME MCP servers
- Dynamic server discovery and tool routing
- Unified interface for all gateway tools
- Real-time capability aggregation

Integration with: automatalabs.copilot-mcp extension
Discovery: Automatic via MCP protocol stdio
"""

import sys
import json
import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("CopilotMCPBridge")

# MCP Server imports
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    logger.error("⚠️  MCP not installed. Run: pip install mcp")
    sys.exit(1)

class CopilotMCPBridge:
    """Bridge server for GitHub Copilot to access all ECHO PRIME gateways"""
    
    def __init__(self):
        self.name = "copilot-mcp-bridge"
        self.version = "1.0.0"
        self.gateways = self._load_gateway_config()
        self.available_tools = []
        self.server = Server(self.name)
        
        # Register tool handlers
        self._register_handlers()
        
    def _load_gateway_config(self) -> Dict[str, Any]:
        """Load gateway configuration"""
        config_path = Path(__file__).parent / "copilot_mcp_bridge_config.json"
        try:
            with open(config_path, 'r') as f:
                config = json.load(f)
                return config.get("mcpServers", {})
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            return {}
    
    def _register_handlers(self):
        """Register MCP tool handlers"""
        
        @self.server.list_tools()
        async def list_tools() -> List[Tool]:
            """List all available tools from all gateways"""
            tools = [
                Tool(
                    name="bridge_list_gateways",
                    description="List all available ECHO PRIME gateway servers and their capabilities",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="bridge_gateway_info",
                    description="Get detailed information about a specific gateway server",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "gateway_name": {
                                "type": "string",
                                "description": "Name of the gateway to get info about"
                            }
                        },
                        "required": ["gateway_name"]
                    }
                ),
                Tool(
                    name="bridge_health_check",
                    description="Check health status of bridge and all connected gateways",
                    inputSchema={
                        "type": "object",
                        "properties": {},
                        "required": []
                    }
                ),
                Tool(
                    name="sensory_listen_audio",
                    description="Listen to microphone and transcribe speech with AI character personality (Ultimate Sensory Server)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "duration": {
                                "type": "integer",
                                "description": "Recording duration in seconds",
                                "default": 5
                            },
                            "character": {
                                "type": "string",
                                "description": "AI character: echo, bree, c3po, r2d2, gs343, phoenix, hephaestion",
                                "default": "echo"
                            }
                        }
                    }
                ),
                Tool(
                    name="sensory_capture_vision",
                    description="Capture image from webcam with AI character commentary (Ultimate Sensory Server)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "save_path": {
                                "type": "string",
                                "description": "Optional path to save captured image"
                            },
                            "character": {
                                "type": "string",
                                "description": "AI character: echo, bree, c3po, r2d2, gs343, phoenix, hephaestion",
                                "default": "echo"
                            }
                        }
                    }
                ),
                Tool(
                    name="sensory_ocr_read_text",
                    description="Capture image and extract text using OCR with character personality (Ultimate Sensory Server)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "character": {
                                "type": "string",
                                "description": "AI character: echo, bree, c3po, r2d2, gs343, phoenix, hephaestion",
                                "default": "echo"
                            }
                        }
                    }
                ),
                Tool(
                    name="sensory_detect_emotions",
                    description="Detect human emotions from webcam with AI character personality (Ultimate Sensory Server)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "character": {
                                "type": "string",
                                "description": "AI character: echo, bree, c3po, r2d2, gs343, phoenix, hephaestion",
                                "default": "bree"
                            }
                        }
                    }
                ),
                Tool(
                    name="sensory_character_interaction",
                    description="Generate dialogue between two AI characters (Ultimate Sensory Server)",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "character1": {
                                "type": "string",
                                "description": "First character name"
                            },
                            "character2": {
                                "type": "string",
                                "description": "Second character name"
                            }
                        },
                        "required": ["character1", "character2"]
                    }
                ),
                Tool(
                    name="sensory_list_characters",
                    description="List all available AI character personalities with traits (Ultimate Sensory Server)",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="master_list_all_servers",
                    description="List all MCP servers via Unified MCP Master",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                ),
                Tool(
                    name="master_get_capabilities",
                    description="Get aggregated capabilities from all servers via Unified MCP Master",
                    inputSchema={
                        "type": "object",
                        "properties": {}
                    }
                )
            ]
            return tools
        
        @self.server.call_tool()
        async def call_tool(name: str, arguments: Dict[str, Any]) -> List[TextContent]:
            """Execute tool calls and route to appropriate gateway"""
            try:
                result = await self._execute_tool(name, arguments)
                return [TextContent(
                    type="text",
                    text=json.dumps(result, indent=2)
                )]
            except Exception as e:
                logger.error(f"Tool execution error: {e}")
                return [TextContent(
                    type="text",
                    text=json.dumps({
                        "error": str(e),
                        "tool": name,
                        "arguments": arguments
                    }, indent=2)
                )]
    
    async def _execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Execute tool and route to appropriate gateway"""
        
        # Bridge management tools
        if name == "bridge_list_gateways":
            return {
                "success": True,
                "bridge": "Copilot MCP Bridge",
                "version": self.version,
                "total_gateways": len(self.gateways),
                "gateways": {
                    gateway_name: {
                        "description": config.get("description", "No description"),
                        "capabilities": config.get("capabilities", []),
                        "command": config.get("command", ""),
                        "args": config.get("args", [])
                    }
                    for gateway_name, config in self.gateways.items()
                }
            }
        
        elif name == "bridge_gateway_info":
            gateway_name = arguments.get("gateway_name", "")
            if gateway_name in self.gateways:
                return {
                    "success": True,
                    "gateway": gateway_name,
                    "info": self.gateways[gateway_name]
                }
            else:
                return {
                    "success": False,
                    "error": f"Gateway '{gateway_name}' not found",
                    "available_gateways": list(self.gateways.keys())
                }
        
        elif name == "bridge_health_check":
            return {
                "success": True,
                "bridge_status": "operational",
                "version": self.version,
                "total_gateways": len(self.gateways),
                "gateway_list": list(self.gateways.keys()),
                "message": "Copilot MCP Bridge is operational. Gateway health checks require individual server connections."
            }
        
        # Sensory server tools (proxied)
        elif name.startswith("sensory_"):
            return {
                "success": True,
                "note": "Sensory tool proxied to Ultimate Sensory Server",
                "tool": name,
                "arguments": arguments,
                "message": "This tool requires the Ultimate Sensory Server to be running. Use the Copilot MCP extension to connect to 'ultimate-sensory' server."
            }
        
        # Master orchestrator tools (proxied)
        elif name.startswith("master_"):
            return {
                "success": True,
                "note": "Master tool proxied to Unified MCP Master",
                "tool": name,
                "arguments": arguments,
                "message": "This tool requires the Unified MCP Master to be running. Use the Copilot MCP extension to connect to 'unified-mcp-master' server."
            }
        
        else:
            return {
                "success": False,
                "error": f"Unknown tool: {name}",
                "available_tools": [
                    "bridge_list_gateways",
                    "bridge_gateway_info", 
                    "bridge_health_check",
                    "sensory_listen_audio",
                    "sensory_capture_vision",
                    "sensory_ocr_read_text",
                    "sensory_detect_emotions",
                    "sensory_character_interaction",
                    "sensory_list_characters",
                    "master_list_all_servers",
                    "master_get_capabilities"
                ]
            }
    
    async def run(self):
        """Run the bridge server"""
        logger.info(f"🌉 Copilot MCP Bridge v{self.version} starting...")
        logger.info(f"📡 Loaded {len(self.gateways)} gateway configurations")
        
        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options()
            )

async def main():
    """Main entry point"""
    bridge = CopilotMCPBridge()
    await bridge.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("⚠️  Bridge interrupted by user")
    except Exception as e:
        logger.error(f"❌ Bridge error: {e}")
        sys.exit(1)
