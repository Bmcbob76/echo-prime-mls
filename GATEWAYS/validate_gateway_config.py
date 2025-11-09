#!/usr/bin/env python3
"""
🔍 GATEWAY CONFIGURATION VALIDATOR
Verifies all HTTP gateways and standalone services are properly configured in ULTIMATE_MLS_LAUNCHER.py

Commander Bobby Don McWilliams II - Authority Level 11.0
"""

import sys
from pathlib import Path

# Import the launcher module to check configurations
sys.path.insert(0, str(Path(__file__).parent))

# Import the config dictionaries
gateways_dir = Path(__file__).parent
launcher_path = gateways_dir.parent / "ULTIMATE_MLS_LAUNCHER.py"

if not launcher_path.exists():
    print(f"❌ ULTIMATE_MLS_LAUNCHER.py not found at: {launcher_path}")
    sys.exit(1)

# Parse the launcher file to extract configurations
print(f"📄 Parsing: {launcher_path}")

HTTP_GATEWAYS = {}
STANDALONE_SERVICES = {}

# Simple parsing (reading the config dictionaries from file)
exec_globals = {}
with open(launcher_path, 'r', encoding='utf-8') as f:
    content = f.read()
    
    # Extract HTTP_GATEWAYS
    if 'HTTP_GATEWAYS = {' in content:
        start = content.find('HTTP_GATEWAYS = {')
        # Find matching closing brace
        brace_count = 0
        in_dict = False
        end = start
        for i in range(start, len(content)):
            if content[i] == '{':
                brace_count += 1
                in_dict = True
            elif content[i] == '}':
                brace_count -= 1
                if in_dict and brace_count == 0:
                    end = i + 1
                    break
        
        http_gateways_code = content[start:end]
        exec(http_gateways_code, exec_globals)
        HTTP_GATEWAYS = exec_globals.get('HTTP_GATEWAYS', {})
    
    # Extract STANDALONE_SERVICES
    if 'STANDALONE_SERVICES = {' in content:
        start = content.find('STANDALONE_SERVICES = {')
        brace_count = 0
        in_dict = False
        end = start
        for i in range(start, len(content)):
            if content[i] == '{':
                brace_count += 1
                in_dict = True
            elif content[i] == '}':
                brace_count -= 1
                if in_dict and brace_count == 0:
                    end = i + 1
                    break
        
        standalone_services_code = content[start:end]
        exec(standalone_services_code, exec_globals)
        STANDALONE_SERVICES = exec_globals.get('STANDALONE_SERVICES', {})

print(f"✅ Parsed {len(HTTP_GATEWAYS)} HTTP Gateways")
print(f"✅ Parsed {len(STANDALONE_SERVICES)} Standalone Services")

# Check GATEWAYS directory
gateways_dir = Path(__file__).parent
print(f"\n📁 GATEWAYS Directory: {gateways_dir}")
print(f"   Exists: {'✅ YES' if gateways_dir.exists() else '❌ NO'}")

# Validate HTTP Gateway Scripts
print(f"\n📡 HTTP GATEWAY SERVERS ({len(HTTP_GATEWAYS)} configured)")
print("=" * 80)

missing_scripts = []
found_scripts = []

for gateway_id, config in HTTP_GATEWAYS.items():
    script_path = gateways_dir / config['script']
    exists = script_path.exists()
    status = "✅" if exists else "❌"
    
    print(f"{status} [{config['port']:4d}] {gateway_id:30s} - {config['script']}")
    
    if exists:
        found_scripts.append(gateway_id)
    else:
        missing_scripts.append((gateway_id, script_path))

# Validate Standalone Services
print(f"\n⚙️ STANDALONE SERVICES ({len(STANDALONE_SERVICES)} configured)")
print("=" * 80)

missing_services = []
found_services = []

for service_id, config in STANDALONE_SERVICES.items():
    script_path = gateways_dir / config['script']
    exists = script_path.exists()
    status = "✅" if exists else "❌"
    args_str = f" {' '.join(config.get('args', []))}" if config.get('args') else ""
    
    print(f"{status} {service_id:30s} - {config['script']}{args_str}")
    
    if exists:
        found_services.append(service_id)
    else:
        missing_services.append((service_id, script_path))

# Summary
print(f"\n{'='*80}")
print("📊 VALIDATION SUMMARY")
print(f"{'='*80}")

total_configured = len(HTTP_GATEWAYS) + len(STANDALONE_SERVICES)
total_found = len(found_scripts) + len(found_services)
total_missing = len(missing_scripts) + len(missing_services)

print(f"✅ Total Configured: {total_configured}")
print(f"✅ Scripts Found:    {total_found}")
print(f"❌ Scripts Missing:  {total_missing}")

if missing_scripts or missing_services:
    print(f"\n⚠️ MISSING FILES:")
    print("=" * 80)
    for gateway_id, path in missing_scripts:
        print(f"   ❌ {gateway_id}: {path}")
    for service_id, path in missing_services:
        print(f"   ❌ {service_id}: {path}")
else:
    print(f"\n🎉 ALL SCRIPTS FOUND - READY TO LAUNCH!")

# Port Conflict Check
print(f"\n🔌 PORT ALLOCATION CHECK")
print("=" * 80)

ports_used = {}
for gateway_id, config in HTTP_GATEWAYS.items():
    port = config['port']
    if port in ports_used:
        print(f"⚠️ PORT CONFLICT: Port {port} assigned to both {ports_used[port]} and {gateway_id}")
    else:
        ports_used[port] = gateway_id

print(f"✅ {len(ports_used)} unique ports assigned (9400-9416, 5200, 8200, 9420)")
print(f"   Ports: {sorted(ports_used.keys())}")

# Exit code
if total_missing > 0:
    print(f"\n⚠️ WARNING: {total_missing} scripts not found. Some services will fail to launch.")
    sys.exit(1)
else:
    print(f"\n✅ VALIDATION COMPLETE - ALL SYSTEMS GO!")
    sys.exit(0)
