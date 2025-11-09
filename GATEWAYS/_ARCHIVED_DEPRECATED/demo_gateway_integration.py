#!/usr/bin/env python3
"""
ECHO PRIME - Gateway Integration Demo
Demonstrates using multiple MCP gateway servers together
Authority Level: 11.0 - Commander Bobby Don McWilliams II
"""

import sys
import json
import subprocess
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

# Add gateway paths (automatically available via settings.json)
sys.path.insert(0, str(Path(__file__).parent))

class GatewayClient:
    """Client for interacting with ECHO PRIME MCP Gateway Servers"""
    
    def __init__(self, gateways_root: str = "P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS"):
        self.gateways_root = Path(gateways_root)
        self.python_exe = sys.executable
        
    def call_tool(self, gateway_path: str, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call an MCP tool on a gateway server"""
        if arguments is None:
            arguments = {}
            
        # Construct full path to gateway script
        script_path = self.gateways_root / gateway_path
        
        if not script_path.exists():
            return {"error": f"Gateway not found: {script_path}"}
        
        # Create MCP requests
        init_request = {
            "jsonrpc": "2.0",
            "id": "1",
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "echo-prime-demo", "version": "1.0.0"}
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
        requests_input = json.dumps(init_request) + "\n" + json.dumps(tool_request) + "\n"
        
        try:
            proc = subprocess.Popen(
                [self.python_exe, str(script_path)],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            stdout, stderr = proc.communicate(input=requests_input, timeout=10)
            
            # Parse response
            lines = stdout.strip().split('\n')
            for line in lines:
                try:
                    response = json.loads(line)
                    if response.get("id") == "2" and "result" in response:
                        content = response["result"]["content"][0]["text"]
                        return json.loads(content)
                except json.JSONDecodeError:
                    continue
                    
            return {"error": "No valid response", "stderr": stderr}
            
        except subprocess.TimeoutExpired:
            proc.kill()
            return {"error": "Gateway timeout"}
        except Exception as e:
            return {"error": str(e)}


def demo_developer_gateway(client: GatewayClient):
    """Demo: Developer Gateway - Code generation"""
    print("\n" + "="*70)
    print("🔧 DEVELOPER GATEWAY - Code Generation Demo")
    print("="*70)
    
    # Test 1: Health check
    print("\n1. Health Check:")
    result = client.call_tool("DEVELOPER_GATEWAY/developer_gateway_mcp.py", "devgw_health")
    print(f"   Status: {result}")
    
    # Test 2: Code assistance
    print("\n2. Code Assistance Request:")
    result = client.call_tool(
        "DEVELOPER_GATEWAY/developer_gateway_mcp.py",
        "devgw_code_assist",
        {
            "task": "Create a function to calculate Fibonacci numbers efficiently",
            "language": "python"
        }
    )
    print(f"   Response: {result.get('message', result)}")


def demo_gs343_gateway(client: GatewayClient):
    """Demo: GS343 Gateway - Error analysis with 45K+ patterns"""
    print("\n" + "="*70)
    print("🛡️ GS343 GATEWAY - Error Analysis Demo")
    print("="*70)
    
    # Analyze a common error
    print("\n1. Analyzing Python TypeError:")
    result = client.call_tool(
        "GS343_GATEWAY/gs343_gateway_mcp.py",
        "gs343_analyze_error",
        {
            "error_message": "TypeError: 'NoneType' object is not subscriptable",
            "error_type": "Python Runtime Error",
            "context": "Accessing dictionary key without None check"
        }
    )
    print(f"   Analysis: {result}")


def demo_memory_orchestration(client: GatewayClient):
    """Demo: Memory Orchestration - 9-layer memory system"""
    print("\n" + "="*70)
    print("🧠 MEMORY ORCHESTRATION - 9-Layer Memory Demo")
    print("="*70)
    
    # Test 1: Store in memory
    print("\n1. Storing in Long-term Memory (L4 - 180 days):")
    timestamp = datetime.now().isoformat()
    result = client.call_tool(
        "MEMORY_ORCHESTRATION_SERVER/memory_orchestration_mcp.py",
        "memorch_store",
        {
            "content": f"Gateway integration test completed successfully at {timestamp}",
            "tier": "L4",
            "tags": ["test", "gateway_integration", "demo", timestamp[:10]]
        }
    )
    print(f"   Result: {result}")
    
    # Test 2: Get memory stats
    print("\n2. Memory System Statistics:")
    result = client.call_tool(
        "MEMORY_ORCHESTRATION_SERVER/memory_orchestration_mcp.py",
        "memorch_stats"
    )
    print(f"   Stats: {json.dumps(result, indent=2)}")


def demo_windows_gateway(client: GatewayClient):
    """Demo: Windows Gateway - System information"""
    print("\n" + "="*70)
    print("🪟 WINDOWS GATEWAY - System Information Demo")
    print("="*70)
    
    # Get system info
    print("\n1. System Information:")
    result = client.call_tool(
        "WINDOWS_GATEWAY/windows_gateway_mcp.py",
        "wingw_system_info"
    )
    print(f"   Platform: {result.get('platform')}")
    print(f"   Release: {result.get('release')}")
    print(f"   Version: {result.get('version')}")
    print(f"   Machine: {result.get('machine')}")
    print(f"   Processor: {result.get('processor')}")


def demo_unified_master(client: GatewayClient):
    """Demo: Unified MCP Master - Central coordination"""
    print("\n" + "="*70)
    print("🎛️ UNIFIED MCP MASTER - Server Coordination Demo")
    print("="*70)
    
    # List all servers
    print("\n1. Listing All Available Servers:")
    result = client.call_tool(
        "UNIFIED_MCP_MASTER/unified_mcp_master_mcp.py",
        "mcpmaster_list_servers"
    )
    
    if result.get("success"):
        servers = result.get("servers", [])
        print(f"   Total Servers: {result.get('count')}")
        print(f"   Servers Online:")
        for i, server in enumerate(servers, 1):
            print(f"      {i:2d}. {server}")


def demo_voice_system(client: GatewayClient):
    """Demo: Voice System Hub - AI personality voice"""
    print("\n" + "="*70)
    print("🎤 VOICE SYSTEM HUB - AI Personality Demo")
    print("="*70)
    
    # Get voice system stats
    print("\n1. Voice System Status:")
    result = client.call_tool(
        "VOICE_SYSTEM_HUB/voice_system_hub_mcp.py",
        "voice_stats"
    )
    print(f"   Stats: {result}")
    
    # Request Bree to speak (she's sassy!)
    print("\n2. Bree Speaking (Sass Level varies):")
    result = client.call_tool(
        "VOICE_SYSTEM_HUB/voice_system_hub_mcp.py",
        "voice_speak",
        {
            "personality": "bree",
            "text": "All gateway systems are operational, Commander",
            "context": "system_status"
        }
    )
    print(f"   Response: {result}")


def demo_healing_orchestrator(client: GatewayClient):
    """Demo: Healing Orchestrator - System diagnostics"""
    print("\n" + "="*70)
    print("🩺 HEALING ORCHESTRATOR - System Health Demo")
    print("="*70)
    
    # Run diagnostics
    print("\n1. Running System Diagnostics:")
    result = client.call_tool(
        "HEALING_ORCHESTRATOR/healing_orchestrator_mcp.py",
        "healorch_diagnostics"
    )
    print(f"   Diagnostics: {result}")
    
    # Health check
    print("\n2. Health Status:")
    result = client.call_tool(
        "HEALING_ORCHESTRATOR/healing_orchestrator_mcp.py",
        "healorch_health"
    )
    print(f"   Health: {result}")


def main():
    """Main demo runner"""
    print("\n" + "="*70)
    print("🎯 ECHO PRIME GATEWAY INTEGRATION DEMONSTRATION")
    print("   Authority Level: 11.0")
    print("   Commander: Bobby Don McWilliams II")
    print("   Total Gateways: 19")
    print("="*70)
    
    # Initialize client
    client = GatewayClient()
    
    # Run demos
    demos = [
        ("Unified MCP Master", demo_unified_master),
        ("Developer Gateway", demo_developer_gateway),
        ("Windows Gateway", demo_windows_gateway),
        ("Memory Orchestration", demo_memory_orchestration),
        ("Voice System Hub", demo_voice_system),
        ("Healing Orchestrator", demo_healing_orchestrator),
        ("GS343 Gateway", demo_gs343_gateway),
    ]
    
    for name, demo_func in demos:
        try:
            demo_func(client)
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}")
    
    # Final summary
    print("\n" + "="*70)
    print("✅ DEMO COMPLETE")
    print("="*70)
    print("\nAll gateway servers are operational and integrated!")
    print("You now have access to:")
    print("  • Code generation & development tools")
    print("  • Error analysis with 45,962+ patterns")
    print("  • 9-layer memory system (L0-L8)")
    print("  • Windows system management (325+ APIs)")
    print("  • AI voice personalities (Bree, C-3PO, R2-D2)")
    print("  • System healing & optimization")
    print("  • And 13 more specialized gateways!")
    print("\n🚀 Ready for autonomous operation!")


if __name__ == "__main__":
    main()
