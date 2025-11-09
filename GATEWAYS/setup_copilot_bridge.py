#!/usr/bin/env python3
"""
COPILOT MCP BRIDGE - Setup and Installation Script
Commander Bobby Don McWilliams II - Authority Level: 11.0

This script helps configure GitHub Copilot to use the MCP bridge
and connect to all ECHO PRIME gateway servers.
"""

import json
import os
import sys
from pathlib import Path

def get_vscode_settings_path():
    """Get the VS Code user settings.json path"""
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "")
        if not appdata:
            raise ValueError("APPDATA environment variable not found")
        return Path(appdata) / "Code" / "User" / "settings.json"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "Code" / "User" / "settings.json"
    else:
        return Path.home() / ".config" / "Code" / "User" / "settings.json"

def load_settings():
    """Load VS Code settings"""
    settings_path = get_vscode_settings_path()
    if settings_path.exists():
        with open(settings_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_settings(settings):
    """Save VS Code settings"""
    settings_path = get_vscode_settings_path()
    settings_path.parent.mkdir(parents=True, exist_ok=True)
    with open(settings_path, 'w', encoding='utf-8') as f:
        json.dump(settings, f, indent=2)
    print(f"✅ Settings saved to: {settings_path}")

def load_bridge_config():
    """Load bridge configuration"""
    config_path = Path(__file__).parent / "copilot_mcp_bridge_config.json"
    with open(config_path, 'r') as f:
        return json.load(f)

def setup_copilot_mcp_bridge():
    """Setup the Copilot MCP Bridge in VS Code settings"""
    print("🌉 Setting up Copilot MCP Bridge...")
    print("=" * 60)
    
    # Load current settings
    settings = load_settings()
    print(f"📖 Loaded VS Code settings from: {get_vscode_settings_path()}")
    
    # Load bridge config
    bridge_config = load_bridge_config()
    mcp_servers = bridge_config.get("mcpServers", {})
    
    # Ensure mcp.servers exists
    if "mcp.servers" not in settings:
        settings["mcp.servers"] = {}
    
    # Add bridge configuration
    print(f"\n📡 Configuring {len(mcp_servers)} MCP servers...")
    
    for server_name, server_config in mcp_servers.items():
        settings["mcp.servers"][server_name] = {
            "command": server_config.get("command", "python"),
            "args": server_config.get("args", []),
            "description": server_config.get("description", "")
        }
        print(f"   ✓ {server_name}")
    
    # Enable auto-start
    settings["mcp.serverAutoStart"] = True
    
    # Save settings
    print("\n💾 Saving configuration...")
    save_settings(settings)
    
    print("\n" + "=" * 60)
    print("✅ Copilot MCP Bridge setup complete!")
    print("\n📋 Next steps:")
    print("   1. Restart VS Code")
    print("   2. Open GitHub Copilot Chat")
    print("   3. Type '@mcp' to see available servers")
    print("   4. Use tools like: bridge_list_gateways, sensory_listen_audio, etc.")
    print("\n🎯 Available Servers:")
    for name in mcp_servers.keys():
        print(f"   - {name}")
    print("\n" + "=" * 60)

def verify_installation():
    """Verify the installation"""
    print("\n🔍 Verifying installation...")
    
    # Check if MCP extension is mentioned in settings
    settings = load_settings()
    
    if "mcp.servers" in settings and len(settings["mcp.servers"]) > 0:
        print(f"✅ Found {len(settings['mcp.servers'])} MCP servers configured")
        return True
    else:
        print("⚠️  No MCP servers found in settings")
        return False

def show_status():
    """Show current bridge status"""
    print("\n📊 Copilot MCP Bridge Status")
    print("=" * 60)
    
    bridge_config = load_bridge_config()
    settings = load_settings()
    
    print(f"Bridge Version: {bridge_config['bridge_info']['version']}")
    print(f"Total Gateways: {bridge_config['bridge_info']['total_servers']}")
    print(f"VS Code Settings: {get_vscode_settings_path()}")
    
    if "mcp.servers" in settings:
        configured = len(settings["mcp.servers"])
        print(f"Configured Servers: {configured}")
    else:
        print("Configured Servers: 0")
    
    print("\n🎯 Available Gateway Servers:")
    for name, config in bridge_config["mcpServers"].items():
        desc = config.get("description", "No description")
        print(f"\n   {name}")
        print(f"   └─ {desc}")
        caps = config.get("capabilities", [])
        if caps:
            print(f"   └─ Capabilities: {len(caps)}")

def main():
    """Main setup function"""
    print("\n" + "=" * 60)
    print("🚀 COPILOT MCP BRIDGE SETUP")
    print("Commander Bobby Don McWilliams II - Authority 11.0")
    print("=" * 60 + "\n")
    
    if len(sys.argv) > 1:
        cmd = sys.argv[1].lower()
        if cmd == "status":
            show_status()
        elif cmd == "verify":
            verify_installation()
        else:
            print(f"Unknown command: {cmd}")
            print("Available commands: setup, status, verify")
    else:
        # Default: run setup
        setup_copilot_mcp_bridge()
        verify_installation()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
