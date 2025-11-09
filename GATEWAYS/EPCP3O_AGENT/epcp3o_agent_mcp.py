#!/usr/bin/env python3
"""
EPCP3O_AGENT - MCP Gateway (GATEWAYS)
Commander: Bobby Don McWilliams II
Authority Level: 11.0

Purpose:
- Consolidated MCP stdio gateway for EPCP3O Agent operations
- Expose tools for autonomous task execution
- Integrate with EPCP3O consciousness system

Discovery Hints:
- Type: MCP (stdio)
- Entry: stdio JSON-RPC server

Tools:
- epcp3o_health {}
- epcp3o_execute { task }
- epcp3o_status {}
- epcp3o_memory { action, data? }
"""

import sys
import json
import asyncio
import logging
from typing import Any, Dict

logger = logging.getLogger("EPCP3OAgentMCP")
logging.basicConfig(level=logging.INFO)

class EPCP3OAgentMCPServer:
    def __init__(self) -> None:
        self.client_type = "unknown"

    def get_tools(self):
        return [
            {"name": "epcp3o_health", "description": "Check EPCP3O Agent MCP health", "inputSchema": {"type": "object", "properties": {}, "required": []}},
            {"name": "epcp3o_execute", "description": "Execute autonomous task", "inputSchema": {"type": "object", "properties": {"task": {"type": "string"}}, "required": ["task"]}},
            {"name": "epcp3o_status", "description": "Get EPCP3O status", "inputSchema": {"type": "object", "properties": {}, "required": []}},
            {"name": "epcp3o_memory", "description": "Memory operations", "inputSchema": {"type": "object", "properties": {"action": {"type": "string"}, "data": {"type": "object", "default": {}}}, "required": ["action"]}},
        ]

    async def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if name == "epcp3o_health":
                return {"success": True, "service": "EPCP3O_AGENT_MCP", "status": "operational"}
            elif name == "epcp3o_execute":
                return {"success": True, "message": "Execute stub - autonomous task queued", "task": arguments.get("task", "")}
            elif name == "epcp3o_status":
                return {"success": True, "status": "active", "mode": "autonomous"}
            elif name == "epcp3o_memory":
                return {"success": True, "message": "Memory operation stub", "action": arguments.get("action", "")}
            else:
                return {"success": False, "error": f"Unknown tool: {name}"}
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"success": False, "error": str(e)}

async def handle_jsonrpc(server: EPCP3OAgentMCPServer, request: Dict[str, Any]) -> Dict[str, Any]:
    method = request.get("method")
    params = request.get("params", {})
    req_id = request.get("id")

    # CRITICAL FIX: Claude Desktop v0.14.4 has broken Zod validation for id field
    # Force all IDs to string to avoid union type validation bug
    if req_id is not None:
        req_id = str(req_id)

    if method == "initialize":
        server.client_type = params.get("clientInfo", {}).get("name", "unknown")
        return {"jsonrpc": "2.0", "id": req_id, "result": {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "epcp3o_agent_mcp", "version": "1.0.0"}}}
    elif method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": server.get_tools()}}
    elif method == "tools/call":
        tool_name = params.get("name")
        tool_args = params.get("arguments", {})
        result = await server.execute_tool(tool_name, tool_args)
        return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": json.dumps(result, indent=2)}]}}
    else:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

async def main_loop():
    server = EPCP3OAgentMCPServer()
    logger.info("EPCP3O Agent MCP Server started (stdio)")

    while True:
        try:
            line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
            if not line:
                break
            request = json.loads(line.strip())
            response = await handle_jsonrpc(server, request)
            print(json.dumps(response), flush=True)
        except json.JSONDecodeError as e:
            logger.error(f"JSON decode error: {e}")
        except Exception as e:
            logger.error(f"Error in main loop: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(main_loop())
    except KeyboardInterrupt:
        logger.info("Shutdown requested")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
