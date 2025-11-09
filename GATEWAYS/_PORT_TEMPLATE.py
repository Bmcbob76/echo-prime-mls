# UNIVERSAL PORT CONFIGURATION TEMPLATE
# Copy this to all gateway servers

import os
import sys

# Dynamic port assignment from launcher
# Priority: 1. Environment variable, 2. Command line arg, 3. Fallback default
def get_gateway_port(fallback_port: int) -> int:
    """
    Get port from environment or command line.
    Launcher sets GATEWAY_PORT environment variable.
    """
    # Try environment variable first (set by launcher)
    port = os.environ.get('GATEWAY_PORT')
    if port:
        return int(port)
    
    # Try command line argument
    if len(sys.argv) > 1:
        try:
            return int(sys.argv[1])
        except ValueError:
            pass
    
    # Fallback to default
    return fallback_port

# Usage in each server:
# PORT = get_gateway_port(9400)  # 9400 is fallback if launcher doesn't set it
