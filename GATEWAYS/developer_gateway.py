#!/usr/bin/env python3
"""
Developer Gateway (Phase 2)
HTTP proxy layer to expose GPU Inference Server's MCP tool-calling endpoint
under a unified developer-facing API.

Endpoints:
- GET  /health
- POST /api/generate_with_mcp  -> proxies to GPU_INFER_URL/api/generate_with_mcp

Env:
- GPU_INFER_URL (default http://127.0.0.1:8070)
- HOST (default 127.0.0.1)
- PORT (default 9500)

Run:
  H:\Tools\python.exe -m uvicorn developer_gateway:app --host 127.0.0.1 --port 9500
"""

import os
import logging
from typing import Any, Dict, Optional

import requests
from fastapi import FastAPI, HTTPException, Request

logger = logging.getLogger("DeveloperGateway")
logging.basicConfig(level=logging.INFO)

GPU_INFER_URL = os.environ.get("GPU_INFER_URL", "http://127.0.0.1:8070").rstrip("/")

app = FastAPI(title="Developer Gateway", version="0.1.0")


@app.get("/health")
def health():
    try:
        r = requests.get(f"{GPU_INFER_URL}/health", timeout=3)
        ok = (r.status_code == 200)
    except Exception:
        ok = False
    return {"status": "healthy", "gpu_infer": ok, "gpu_infer_url": GPU_INFER_URL}


@app.post("/api/generate_with_mcp")
def generate_with_mcp_proxy(body: Dict[str, Any]):
    """
    Proxy request to GPU Inference Server's /api/generate_with_mcp.
    Passes through JSON and returns remote response verbatim on success.
    """
    try:
        url = f"{GPU_INFER_URL}/api/generate_with_mcp"
        r = requests.post(url, json=body, timeout=120)
        if r.status_code != 200:
            raise HTTPException(status_code=r.status_code, detail=r.text)
        try:
            return r.json()
        except Exception:
            # If backend didn't return JSON, return raw text
            return {"success": True, "raw": r.text}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"/api/generate_with_mcp proxy failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "9500"))
    uvicorn.run("developer_gateway:app", host=host, port=port, reload=False)
