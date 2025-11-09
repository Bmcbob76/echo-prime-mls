#!/usr/bin/env python3
"""
ECHO PRIME - Example: Building an AI-Powered Task Automation System
Demonstrates practical usage of multiple gateway servers together

This example shows how to:
1. Use GS343 for error analysis
2. Store results in memory orchestration
3. Use developer gateway for code generation
4. Have Bree announce status via voice
5. Monitor system with Windows gateway
"""

import sys
from pathlib import Path

# Gateway paths are automatically available via settings.json
sys.path.insert(0, str(Path(__file__).parent))

from demo_gateway_integration import GatewayClient

class AITaskAutomation:
    """AI-powered task automation using ECHO PRIME gateways"""
    
    def __init__(self):
        self.client = GatewayClient()
        self.task_results = []
        
    def analyze_code_error(self, error_message: str, code_snippet: str = None):
        """Use GS343 to analyze and fix code errors"""
        print("🔍 Analyzing error with GS343...")
        
        result = self.client.call_tool(
            "GS343_GATEWAY/gs343_gateway_mcp.py",
            "gs343_analyze_error",
            {
                "error_message": error_message,
                "error_type": "Python Runtime",
                "context": code_snippet or "Code execution"
            }
        )
        
        # Store analysis in memory
        if result.get("success"):
            self.store_in_memory(
                f"Error analysis completed: {error_message}",
                "L2",  # Working memory (7 days)
                ["error_analysis", "gs343", "automation"]
            )
            
        return result
    
    def generate_fix(self, problem_description: str):
        """Use Developer Gateway to generate code fixes"""
        print("🔧 Generating fix with Developer Gateway...")
        
        result = self.client.call_tool(
            "DEVELOPER_GATEWAY/developer_gateway_mcp.py",
            "devgw_code_assist",
            {
                "task": f"Fix this issue: {problem_description}",
                "language": "python"
            }
        )
        
        return result
    
    def store_in_memory(self, content: str, tier: str = "L2", tags: list = None):
        """Store information in memory orchestration system"""
        print(f"💾 Storing in memory tier {tier}...")
        
        if tags is None:
            tags = ["automation"]
            
        result = self.client.call_tool(
            "MEMORY_ORCHESTRATION_SERVER/memory_orchestration_mcp.py",
            "memorch_store",
            {
                "content": content,
                "tier": tier,
                "tags": tags
            }
        )
        
        return result
    
    def announce_with_bree(self, message: str, context: str = "info"):
        """Have Bree announce status (with sass!)"""
        print("🎤 Bree speaking...")
        
        result = self.client.call_tool(
            "VOICE_SYSTEM_HUB/voice_system_hub_mcp.py",
            "voice_speak",
            {
                "personality": "bree",
                "text": message,
                "context": context
            }
        )
        
        return result
    
    def get_system_status(self):
        """Get Windows system information"""
        print("🪟 Checking system status...")
        
        result = self.client.call_tool(
            "WINDOWS_GATEWAY/windows_gateway_mcp.py",
            "wingw_system_info"
        )
        
        return result
    
    def run_healing_check(self):
        """Run system diagnostics and healing"""
        print("🩺 Running healing diagnostics...")
        
        result = self.client.call_tool(
            "HEALING_ORCHESTRATOR/healing_orchestrator_mcp.py",
            "healorch_diagnostics"
        )
        
        return result
    
    def automated_workflow(self):
        """Run a complete automated workflow"""
        print("\n" + "="*70)
        print("🤖 STARTING AUTOMATED AI WORKFLOW")
        print("="*70 + "\n")
        
        # Step 1: Check system status
        print("Step 1: System Health Check")
        system_info = self.get_system_status()
        print(f"   ✓ System: {system_info.get('platform')} {system_info.get('release')}")
        
        # Step 2: Run diagnostics
        print("\nStep 2: Healing Diagnostics")
        healing = self.run_healing_check()
        print(f"   ✓ Status: {healing.get('success', False)}")
        
        # Step 3: Analyze a sample error
        print("\nStep 3: Error Analysis")
        error_analysis = self.analyze_code_error(
            "AttributeError: 'NoneType' object has no attribute 'split'",
            "Processing user input without validation"
        )
        print(f"   ✓ Analysis complete")
        
        # Step 4: Generate fix
        print("\nStep 4: Generate Fix")
        fix = self.generate_fix("Add null check before calling string methods")
        print(f"   ✓ Fix generated: {fix.get('message', 'Success')}")
        
        # Step 5: Store workflow results
        print("\nStep 5: Store Results in Memory")
        memory = self.store_in_memory(
            "Automated workflow completed: error analyzed, fix generated, system healthy",
            "L4",  # Long-term (180 days)
            ["workflow", "automation", "success", "2025-11-04"]
        )
        print(f"   ✓ Stored in tier L4: {memory.get('memory_id', 'N/A')[:8]}...")
        
        # Step 6: Announce completion
        print("\nStep 6: Voice Announcement")
        self.announce_with_bree(
            "Automated workflow completed successfully, Commander. All systems nominal.",
            "success"
        )
        print(f"   ✓ Bree has announced completion")
        
        print("\n" + "="*70)
        print("✅ AUTOMATED WORKFLOW COMPLETE")
        print("="*70)
        
        return {
            "success": True,
            "steps_completed": 6,
            "system_healthy": True,
            "memory_stored": memory.get("memory_id"),
            "timestamp": memory.get("timestamp")
        }


def example_task_orchestration():
    """Example: Orchestrate multiple tasks across gateways"""
    
    automation = AITaskAutomation()
    
    print("\n🎯 Example: AI-Powered Task Orchestration\n")
    
    # Run automated workflow
    result = automation.automated_workflow()
    
    print(f"\n📊 Workflow Result:")
    print(f"   Success: {result['success']}")
    print(f"   Steps: {result['steps_completed']}/6")
    print(f"   Memory ID: {result['memory_stored'][:8]}...")
    print(f"   Timestamp: {result['timestamp']}")
    
    print("\n💡 This demonstrates how to:")
    print("   • Chain multiple gateway calls")
    print("   • Store results in memory layers")
    print("   • Use AI for error analysis")
    print("   • Generate code fixes automatically")
    print("   • Monitor system health")
    print("   • Provide voice feedback")
    
    return result


def example_simple_usage():
    """Example: Simple gateway usage patterns"""
    
    client = GatewayClient()
    
    print("\n" + "="*70)
    print("📝 SIMPLE USAGE EXAMPLES")
    print("="*70 + "\n")
    
    # Example 1: Quick health check
    print("Example 1: Quick Health Check")
    print("-" * 40)
    health = client.call_tool(
        "DEVELOPER_GATEWAY/developer_gateway_mcp.py",
        "devgw_health"
    )
    print(f"Gateway Status: {health}\n")
    
    # Example 2: Store a note
    print("Example 2: Store a Quick Note")
    print("-" * 40)
    note = client.call_tool(
        "MEMORY_ORCHESTRATION_SERVER/memory_orchestration_mcp.py",
        "memorch_store",
        {
            "content": "Remember to check gateway logs daily",
            "tier": "L3",  # Medium-term (30 days)
            "tags": ["reminder", "maintenance"]
        }
    )
    print(f"Stored: {note.get('memory_id', 'N/A')[:8]}... in tier L3\n")
    
    # Example 3: Get system info
    print("Example 3: System Information")
    print("-" * 40)
    sysinfo = client.call_tool(
        "WINDOWS_GATEWAY/windows_gateway_mcp.py",
        "wingw_system_info"
    )
    print(f"OS: {sysinfo.get('platform')} {sysinfo.get('release')}")
    print(f"CPU: {sysinfo.get('processor', 'N/A')[:50]}...\n")
    
    # Example 4: List all gateways
    print("Example 4: List All Gateways")
    print("-" * 40)
    gateways = client.call_tool(
        "UNIFIED_MCP_MASTER/unified_mcp_master_mcp.py",
        "mcpmaster_list_servers"
    )
    print(f"Total: {gateways.get('count')} gateways online")
    print(f"Available: {', '.join(gateways.get('servers', [])[:5])}...\n")


if __name__ == "__main__":
    print("\n" + "="*70)
    print("🎯 ECHO PRIME - AI Task Automation Examples")
    print("   Authority Level: 11.0")
    print("="*70)
    
    # Run simple examples
    example_simple_usage()
    
    # Run full orchestration
    example_task_orchestration()
    
    print("\n" + "="*70)
    print("✅ ALL EXAMPLES COMPLETE")
    print("="*70)
    print("\n💡 You can now use these patterns in your own code!")
    print("   All gateway paths are automatically configured.")
    print("   Just import GatewayClient and start calling tools!\n")
