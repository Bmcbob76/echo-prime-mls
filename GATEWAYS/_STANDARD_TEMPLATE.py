#!/usr/bin/env python3
"""
STANDARD GATEWAY TEMPLATE
Use this template for all gateway servers

Features:
1. Dynamic port (env > cmdline > default)
2. Process naming (setproctitle)
3. Auto-restart on crash
4. GS343 + Phoenix integration hooks
"""

import os
import sys
import logging
import time
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

try:
    from setproctitle import setproctitle
    HAS_SETPROCTITLE = True
except ImportError:
    HAS_SETPROCTITLE = False

# ============================================================================
# CONFIGURATION - Customize per gateway
# ============================================================================
GATEWAY_NAME = "TEMPLATE_GATEWAY"  # Change this
DEFAULT_PORT = 9999  # Change this
GATEWAY_TITLE = "Template Gateway"  # Change this
GATEWAY_DESCRIPTION = "Template Description"  # Change this

# ============================================================================
# Dynamic Port Resolution
# ============================================================================
def get_port():
    """Get port from environment > command-line > default"""
    # Try environment variable (set by launcher)
    port = os.getenv("GATEWAY_PORT") or os.getenv("PORT")
    if port:
        return int(port)
    
    # Try command-line argument
    if len(sys.argv) > 1:
        try:
            return int(sys.argv[1])
        except ValueError:
            pass
    
    # Use default
    return DEFAULT_PORT

# ============================================================================
# FastAPI Application
# ============================================================================
logging.basicConfig(
    level=logging.INFO,
    format=f"%(asctime)s - {GATEWAY_NAME} - %(levelname)s - %(message)s"
)
logger = logging.getLogger(GATEWAY_NAME)

app = FastAPI(
    title=GATEWAY_TITLE,
    description=GATEWAY_DESCRIPTION,
    version="1.0.0"
)

# CORS for Claude Web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================================
# Endpoints
# ============================================================================
@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "operational",
        "gateway": GATEWAY_NAME,
        "port": PORT
    }

# Add your endpoints here...

# ============================================================================
# Main Execution
# ============================================================================
def main():
    """Main execution with auto-restart"""
    global PORT
    PORT = get_port()
    
    # Set process name for Task Manager visibility
    if HAS_SETPROCTITLE:
        setproctitle(f"Echo_Prime_{GATEWAY_NAME}_{PORT}")
    
    logger.info(f"🔥 {GATEWAY_NAME} starting on port {PORT}")
    
    # Auto-restart loop (Phoenix pattern)
    while True:
        try:
            host = os.getenv("HOST", "127.0.0.1")
            uvicorn.run(
                app,
                host=host,
                port=PORT,
                reload=False,
                access_log=False
            )
        except Exception as e:
            logger.error(f"❌ {GATEWAY_NAME} crashed: {e}")
            logger.info("🔄 Phoenix restart in 5 seconds...")
            time.sleep(5)

if __name__ == "__main__":
    main()
