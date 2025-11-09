#!/usr/bin/env python3
"""
GATEWAY MASS PATCHER
Adds dynamic ports + process naming to all 16 gateway servers

Commander Bobby Don McWilliams II
Authority: 11.0
"""

import os
import re
from pathlib import Path

# Gateway configurations
GATEWAYS = {
    "CRYSTAL_MEMORY_HUB": {"port": 9400, "name": "CrystalMemory"},
    "WINDOWS_OPERATIONS": {"port": 9401, "name": "WindowsOps"},
    "VOICE_SYSTEM_HUB": {"port": 9402, "name": "VoiceSystem"},
    "MASTER_ORCHESTRATOR_HUB": {"port": 9403, "name": "MasterOrch"},
    "EPCP3O_AGENT": {"port": 9404, "name": "EPCP3O"},
    "HEALING_ORCHESTRATOR": {"port": 9405, "name": "PhoenixHeal"},
    "NETWORK_GUARDIAN": {"port": 9406, "name": "NetGuardian"},
    "DEVELOPER_GATEWAY": {"port": 9407, "name": "DevGateway"},
    "DESKTOP_COMMANDER": {"port": 9408, "name": "DeskCommander"},
    "TRAINERS_GATEWAY": {"port": 9410, "name": "Trainers"},
    "HARVESTERS_GATEWAY": {"port": 9411, "name": "Harvesters"},
    "UNIFIED_MCP_MASTER": {"port": 9412, "name": "MCPMaster"},
    "MEMORY_ORCHESTRATION_SERVER": {"port": 9413, "name": "MemoryOrch"},
    "GS343_GATEWAY": {"port": 9414, "name": "GS343"},
    "VSCODE_GATEWAY": {"port": 9415, "name": "VSCode"},
    "OCR_SCREEN": {"port": 9416, "name": "OCR"}
}

GATEWAY_ROOT = Path(r"P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS")

IMPORT_BLOCK = '''try:
    from setproctitle import setproctitle
    HAS_SETPROCTITLE = True
except ImportError:
    HAS_SETPROCTITLE = False
'''

PORT_FUNCTION = '''
def get_dynamic_port(default_port):
    """Get port from env > cmdline > default"""
    port = os.getenv("GATEWAY_PORT") or os.getenv("PORT")
    if port:
        return int(port)
    if len(sys.argv) > 1:
        try:
            return int(sys.argv[1])
        except ValueError:
            pass
    return default_port
'''

def patch_gateway(gateway_name, config):
