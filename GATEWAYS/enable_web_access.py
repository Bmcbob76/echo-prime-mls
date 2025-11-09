"""
Enable Web Access for All Gateways
Updates all gateway HTTP files with CORS and 0.0.0.0 binding
"""

import os
import re

GATEWAYS = [
    "HEALING_ORCHESTRATOR/healing_orchestrator_http.py",
    "CRYSTAL_MEMORY_HUB/crystal_memory_hub_http.py",
    "DEVELOPER_GATEWAY/developer_gateway_http.py",
    "WINDOWS_OPERATIONS/windows_operations_http.py",
    "VOICE_SYSTEM_HUB/voice_system_hub_http.py",
    "NETWORK_GUARDIAN/network_guardian_http.py",
    "MASTER_ORCHESTRATOR_HUB/master_orchestrator_http.py",
    "EPCP3O_AGENT/epcp3o_agent_http.py",
]

BASE_PATH = r"E:\ECHO_XV4\MASTER_LAUNCHER_ULTIMATE\servers\GATEWAYS"

def update_gateway(filepath):
    """Update a single gateway file"""
    print(f"\n🔧 Processing: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    updated = False
    
    # Add CORS import if missing
    if "from fastapi.middleware.cors import CORSMiddleware" not in content:
        content = content.replace(
            "from fastapi import",
            "from fastapi.middleware.cors import CORSMiddleware\nfrom fastapi import"
        )
        updated = True
        print("  ✅ Added CORS import")
    
    # Add CORS middleware after app creation
    if "app.add_middleware" not in content and "FastAPI(" in content:
        # Find app creation
        app_pattern = r'(app = FastAPI\([^)]*\))'
        cors_code = '''\\1

# Enable CORS for Claude Web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)'''
        content = re.sub(app_pattern, cors_code, content, count=1)
        updated = True
        print("  ✅ Added CORS middleware")
    
    # Change host binding
    content = re.sub(r'host="127\.0\.0\.1"', 'host="0.0.0.0"', content)
    content = re.sub(r'host=\'127\.0\.0\.1\'', 'host="0.0.0.0"', content)
    if 'host="0.0.0.0"' in content:
        updated = True
        print("  ✅ Changed host to 0.0.0.0")
    
    # Save if updated
    if updated:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  💾 Saved")
        return True
    else:
        print(f"  ⏭️  No changes needed")
        return False

def main():
    print("🌐 ENABLING WEB ACCESS FOR ALL GATEWAYS\n")
    print("=" * 60)
    
    updated_count = 0
    
    for gateway in GATEWAYS:
        filepath = os.path.join(BASE_PATH, gateway)
        if os.path.exists(filepath):
            if update_gateway(filepath):
                updated_count += 1
        else:
            print(f"\n❌ Not found: {filepath}")
    
    print("\n" + "=" * 60)
    print(f"\n✅ COMPLETE: {updated_count}/{len(GATEWAYS)} gateways updated")
    print("\n🔄 Restart gateways to apply changes")

if __name__ == "__main__":
    main()
