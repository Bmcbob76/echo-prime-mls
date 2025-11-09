#!/usr/bin/env python3
"""
MCP Tool Caller - Helper to call MCP gateway tools
Usage: Call any MCP gateway tool from the command line
"""

import sys
import json
import subprocess
from pathlib import Path

def call_mcp_tool(gateway_script: str, tool_name: str, arguments: dict = None) -> dict:
    """Call an MCP tool and return the result"""
    if arguments is None:
        arguments = {}
    
    # Create MCP requests
    init_request = {
        "jsonrpc": "2.0",
        "id": "1",
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "copilot-helper", "version": "1.0.0"}
        }
    }
    
    tool_request = {
        "jsonrpc": "2.0",
        "id": "2",
        "method": "tools/call",
        "params": {
            "name": tool_name,
            "arguments": arguments
        }
    }
    
    # Send requests to gateway
    requests = json.dumps(init_request) + "\n" + json.dumps(tool_request) + "\n"
    
    try:
        proc = subprocess.Popen(
            [sys.executable, gateway_script],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        stdout, stderr = proc.communicate(input=requests, timeout=5)
        
        # Parse responses
        lines = stdout.strip().split('\n')
        for line in lines:
            try:
                response = json.loads(line)
                if response.get("id") == "2" and "result" in response:
                    return response["result"]
            except json.JSONDecodeError:
                continue
                
    except Exception as e:
        return {"error": str(e)}
    
    return {"error": "No response"}

if __name__ == "__main__":
    # Example usage
    print("🔧 Testing DEVELOPER_GATEWAY tools...\n")
    
    # Test 1: Health check
    result = call_mcp_tool(
        "DEVELOPER_GATEWAY/developer_gateway_mcp.py",
        "devgw_health"
    )
    print("devgw_health:", json.dumps(result, indent=2))
    
    print("\n🔧 Testing UNIFIED_MCP_MASTER tools...\n")
    
    # Test 2: List servers
    result = call_mcp_tool(
        "UNIFIED_MCP_MASTER/unified_mcp_master_mcp.py",
        "mcpmaster_list_servers"
    )
    print("mcpmaster_list_servers:", json.dumps(result, indent=2))
    
    print("\n🔧 Testing WINDOWS_GATEWAY tools...\n")
    
    # Test 3: System info
    result = call_mcp_tool(
        "WINDOWS_GATEWAY/windows_gateway_mcp.py",
        "wingw_system_info"
    )
    print("wingw_system_info:", json.dumps(result, indent=2))
    
    print("\n🔧 Testing MEMORY_ORCHESTRATION tools...\n")
    
    # Test 4: Memory stats
    result = call_mcp_tool(
        "MEMORY_ORCHESTRATION_SERVER/memory_orchestration_mcp.py",
        "memorch_health"
    )
    print("memorch_health:", json.dumps(result, indent=2))
    
    print("\n✅ All tool tests complete!")
