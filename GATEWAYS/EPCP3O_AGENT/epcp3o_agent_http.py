#!/usr/bin/env python3
"""
EPCP3O_AGENT - HTTP Gateway (Port 9402)
Placeholder for EPCP3O Agent functionality.

Exposes:
- GET /health
- POST /execute { task: str }

Run:
  python epcp3o_agent_http.py

Dependencies:
  pip install fastapi uvicorn pydantic
"""

import os
import sys
import time
import logging
from pathlib import Path
from typing import Dict

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

# Process naming
try:
    from setproctitle import setproctitle
    setproctitle("EPCP3O_9404")
except ImportError:
    pass  # Optional dependency

# ---------- Paths ----------
CURRENT_FILE = Path(__file__).resolve()
MLU_ROOT = CURRENT_FILE.parents[3]

# ---------- Logging ----------
log_dir = MLU_ROOT / "logs"
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / "epcp3o_agent_http.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - EPCP3O_AGENT_HTTP - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger("EPCP3O_AGENT_HTTP")

# ---------- FastAPI App ----------
app = FastAPI(title="EPCP3O_AGENT", version="1.0.0")

# Enable CORS for Claude Web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExecuteRequest(BaseModel):
    task: str

# Dynamic port with fallback
DEFAULT_PORT = 9404
PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", DEFAULT_PORT)))

@app.get("/health")
async def health():
    return {"success": True, "service": "EPCP3O_AGENT_HTTP", "port": PORT}

@app.post("/execute")
async def execute(req: ExecuteRequest):
    try:
        # Placeholder for task execution
        result = f"Executed task: {req.task}"
        return {"success": True, "result": result}
    except Exception as e:
        logger.error(f"Execution error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ---------- Main ----------
def main():
    """Main entry with auto-restart on crash"""
    while True:
        try:
            host = os.getenv("HOST", "127.0.0.1")
            logger.info(f"🚀 Starting EPCP3O Agent on {host}:{PORT}")
            uvicorn.run(
                "epcp3o_agent_http:app", 
                host=host, 
                port=PORT, 
                reload=False, 
                access_log=False
            )
        except Exception as e:
            logger.error(f"❌ Server crashed: {e}. Restarting in 5s...")
            time.sleep(5)

if __name__ == "__main__":
    main()
