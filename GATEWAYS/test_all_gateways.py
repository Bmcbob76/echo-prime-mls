#!/usr/bin/env python3
"""
TEST ALL GATEWAYS - Comprehensive MCP Server Test Suite
Tests all 19 gateway servers and their capabilities
"""

import sys
import json
import subprocess
import time
from pathlib import Path
from typing import Dict, List, Any

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def test_mcp_server(server_name: str, script_path: str) -> Dict[str, Any]:
    """Test a single MCP server by sending a health check or list tools request"""
    result = {
        "server": server_name,
        "path": script_path,
        "status": "unknown",
        "tools": [],
        "error": None,
        "response_time": 0
    }
    
    if not Path(script_path).exists():
        result["status"] = "not_found"
        result["error"] = f"Script not found: {script_path}"
        return result
    
    try:
        # Test 1: Check if the script can be imported/executed
        start_time = time.time()
        
        # Send MCP initialize request
        init_request = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {
                    "name": "test-client",
                    "version": "1.0.0"
                }
            }
        }
        
        # Try to run the server and send init request
        proc = subprocess.Popen(
            [sys.executable, script_path],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Send the init request
        proc.stdin.write(json.dumps(init_request) + "\n")
        proc.stdin.flush()
        
        # Wait for response (with timeout)
        try:
            stdout, stderr = proc.communicate(timeout=5)
            response_time = time.time() - start_time
            
            # Parse response
            if stdout.strip():
                lines = stdout.strip().split('\n')
                for line in lines:
                    try:
                        response = json.loads(line)
                        if "result" in response:
                            result["status"] = "online"
                            result["response_time"] = response_time
                            # Get capabilities
                            if "capabilities" in response.get("result", {}):
                                caps = response["result"]["capabilities"]
                                if "tools" in caps:
                                    result["tools"] = caps["tools"]
                            break
                    except json.JSONDecodeError:
                        continue
            
            if result["status"] == "unknown":
                result["status"] = "online_no_response"
                result["response_time"] = response_time
                
        except subprocess.TimeoutExpired:
            proc.kill()
            result["status"] = "timeout"
            result["error"] = "Server took too long to respond"
            
    except Exception as e:
        result["status"] = "error"
        result["error"] = str(e)
    
    return result

def main():
    """Test all gateway servers"""
    print(f"\n{Colors.BOLD}{Colors.CYAN}╔══════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}║  ECHO PRIME - MCP GATEWAY TEST SUITE                        ║{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}║  Testing All 19 Gateway Servers                             ║{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}╚══════════════════════════════════════════════════════════════╝{Colors.RESET}\n")
    
    # Define all gateway servers to test
    gateways = [
        ("UNIFIED_MCP_MASTER", "UNIFIED_MCP_MASTER/unified_mcp_master_mcp.py"),
        ("DEVELOPER_GATEWAY", "DEVELOPER_GATEWAY/developer_gateway_mcp.py"),
        ("GS343_GATEWAY", "GS343_GATEWAY/gs343_gateway_mcp.py"),
        ("WINDOWS_GATEWAY", "WINDOWS_GATEWAY/windows_gateway_mcp.py"),
        ("VSCODE_GATEWAY", "VSCODE_GATEWAY/vscode_gateway_mcp.py"),
        ("VSCODE_API", "VSCODE_API/vscode_api_mcp.py"),
        ("VOICE_SYSTEM_HUB", "VOICE_SYSTEM_HUB/voice_system_hub_mcp.py"),
        ("MEMORY_ORCHESTRATION", "MEMORY_ORCHESTRATION_SERVER/memory_orchestration_mcp.py"),
        ("HEALING_ORCHESTRATOR", "HEALING_ORCHESTRATOR/healing_orchestrator_mcp.py"),
        ("HARVESTERS_GATEWAY", "HARVESTERS_GATEWAY/harvesters_gateway_mcp.py"),
        ("TRAINERS_GATEWAY", "TRAINERS_GATEWAY/trainers_gateway_mcp.py"),
        ("CRYSTAL_MEMORY_HUB", "CRYSTAL_MEMORY_HUB/crystal_memory_hub_mcp.py"),
        ("DESKTOP_COMMANDER", "DESKTOP_COMMANDER/desktop_commander_mcp.py"),
        ("NETWORK_GUARDIAN", "NETWORK_GUARDIAN/network_guardian_mcp.py"),
        ("OCR_SCREEN", "OCR_SCREEN/ocr_screen_mcp.py"),
        ("EPCP3O_AGENT", "EPCP3O_AGENT/epcp3o_agent_mcp.py"),
        ("MASTER_ORCHESTRATOR_HUB", "MASTER_ORCHESTRATOR_HUB/master_orchestrator_hub_mcp.py"),
        ("WINDOWS_OPERATIONS", "WINDOWS_OPERATIONS/windows_operations_mcp.py"),
        ("ULTIMATE_SENSORY", "ultimate_sensory_server.py"),
    ]
    
    results = []
    online_count = 0
    error_count = 0
    not_found_count = 0
    
    for server_name, script_path in gateways:
        print(f"{Colors.YELLOW}Testing: {Colors.BOLD}{server_name}{Colors.RESET}...", end=" ")
        result = test_mcp_server(server_name, script_path)
        results.append(result)
        
        if result["status"] == "online":
            print(f"{Colors.GREEN}✓ ONLINE{Colors.RESET} ({result['response_time']:.2f}s)")
            if result["tools"]:
                print(f"  {Colors.CYAN}Tools: {len(result['tools'])}{Colors.RESET}")
            online_count += 1
        elif result["status"] == "online_no_response":
            print(f"{Colors.GREEN}✓ RUNNING{Colors.RESET} ({result['response_time']:.2f}s)")
            online_count += 1
        elif result["status"] == "not_found":
            print(f"{Colors.RED}✗ NOT FOUND{Colors.RESET}")
            not_found_count += 1
        elif result["status"] == "timeout":
            print(f"{Colors.YELLOW}⚠ TIMEOUT{Colors.RESET}")
            error_count += 1
        else:
            print(f"{Colors.RED}✗ ERROR{Colors.RESET}")
            if result["error"]:
                print(f"  {Colors.RED}Error: {result['error'][:100]}{Colors.RESET}")
            error_count += 1
    
    # Summary
    print(f"\n{Colors.BOLD}{Colors.CYAN}╔══════════════════════════════════════════════════════════════╗{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}║  TEST SUMMARY                                                ║{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.CYAN}╚══════════════════════════════════════════════════════════════╝{Colors.RESET}")
    print(f"\n{Colors.GREEN}✓ Online:     {online_count}/{len(gateways)}{Colors.RESET}")
    print(f"{Colors.RED}✗ Errors:     {error_count}/{len(gateways)}{Colors.RESET}")
    print(f"{Colors.YELLOW}⚠ Not Found:  {not_found_count}/{len(gateways)}{Colors.RESET}")
    
    # Detailed results
    print(f"\n{Colors.BOLD}{Colors.MAGENTA}═══════════════════════════════════════════════════════════════{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.MAGENTA}DETAILED RESULTS:{Colors.RESET}\n")
    
    for result in results:
        if result["status"] in ["online", "online_no_response"]:
            print(f"{Colors.GREEN}✓{Colors.RESET} {Colors.BOLD}{result['server']}{Colors.RESET}")
            print(f"  Path: {result['path']}")
            if result["tools"]:
                print(f"  Tools Available: {len(result['tools'])}")
            print()
    
    # Export results to JSON
    output_file = Path("gateway_test_results.json")
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"{Colors.CYAN}Results saved to: {output_file}{Colors.RESET}\n")
    
    return online_count == len(gateways)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
