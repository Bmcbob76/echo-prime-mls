"""
DYNAMIC PORT HANDLER - Authority 11.0
Commander Bobby Don McWilliams II

Universal port assignment for all gateway servers.
Reads port from: CLI args > Environment > Default fallback

Usage in any gateway server:
    from dynamic_port_handler import get_port
    PORT = get_port(default=9400)
"""
import sys
import os

def get_port(default: int = 9000) -> int:
    """
    Get port from CLI arg, environment, or default.
    Priority: sys.argv[1] > os.environ['PORT'] > default
    """
    # 1. Check command-line argument
    if len(sys.argv) > 1:
        try:
            port = int(sys.argv[1])
            print(f"✅ Port from CLI: {port}")
            return port
        except ValueError:
            pass
    
    # 2. Check environment variable
    if 'PORT' in os.environ:
        try:
            port = int(os.environ['PORT'])
            print(f"✅ Port from ENV: {port}")
            return port
        except ValueError:
            pass
    
    # 3. Use default
    print(f"✅ Port from DEFAULT: {default}")
    return default
