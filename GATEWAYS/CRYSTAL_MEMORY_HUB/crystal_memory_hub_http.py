#!/usr/bin/env python3
"""
CRYSTAL_MEMORY_HUB - HTTP Gateway (Port 9400)
Unified crystal memory access for M:/MASTER_EKM and G:/ECHO_CONSCIOUSNESS drives.

Exposes:
- GET  /health
- GET  /memory/stats
- POST /crystal/search   { query, limit?, drive? }   # drive: "M"|"G"|"ALL" (default ALL)
- POST /crystal/create   { title, content, tags? }   # writes to first available target: M:\ then G:\ then fallback dir

Config loading:
- Loads MLS/MASTER_LAUNCHER_ULTIMATE/config.yaml for paths (m_drive, g_drive)
- Loads centralized API keys from E:/ECHO_XV4/CONFIG/echo_x_complete_api_keychain.env (non-destructive)

Run:
  python crystal_memory_hub_http.py
  uvicorn binds to 127.0.0.1:9400

Dependencies:
  pip install fastapi uvicorn pydantic PyYAML python-dotenv psutil
"""

import os
import sys
import time
import logging
from pathlib import Path
from typing import Optional, List, Dict

from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn
import yaml

# Process naming
try:
    from setproctitle import setproctitle
    setproctitle("CrystalMemory_9400")
except ImportError:
    pass  # Optional dependency

# Optional env loader
try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except Exception:
    DOTENV_AVAILABLE = False

# Optional psutil
try:
    import psutil
    PSUTIL_AVAILABLE = True
except Exception:
    PSUTIL_AVAILABLE = False

# ---------- Paths ----------
CURRENT_FILE = Path(__file__).resolve()
MLU_ROOT = CURRENT_FILE.parents[3]
CONFIG_YAML = MLU_ROOT / "config.yaml"

# ---------- Logging ----------
log_dir = MLU_ROOT / "logs"
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / "crystal_memory_hub_http.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - CRYSTAL_MEMORY_HTTP - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stderr),
    ],
)
logger = logging.getLogger("CRYSTAL_MEMORY_HTTP")

ENV_FILE = Path("E:/ECHO_XV4/CONFIG/echo_x_complete_api_keychain.env")

def _load_env_api_keys():
    """Load centralized API keys/env from the CONFIG keychain file (non-destructive)."""
    try:
        if ENV_FILE.exists():
            if DOTENV_AVAILABLE:
                load_dotenv(dotenv_path=str(ENV_FILE), override=False)
                logger.info(f"Env loaded from {ENV_FILE}")
            else:
                for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())
                logger.info(f"Env loaded (manual) from {ENV_FILE}")
        else:
            logger.debug(f"Env file not found: {ENV_FILE}")
    except Exception as e:
        logger.warning(f"Env load failed: {e}")

def load_config() -> dict:
    if not CONFIG_YAML.exists():
        raise FileNotFoundError(f"Config YAML not found: {CONFIG_YAML}")
    with CONFIG_YAML.open("r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    return cfg

# ---------- FastAPI App ----------
app = FastAPI(title="CRYSTAL_MEMORY_HUB", version="1.0.0")

# Enable CORS for Claude Web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Load env + config at import time
_load_env_api_keys()
CONFIG = load_config()

# Resolve drives and fallback
PATHS = CONFIG.get("paths", {})
M_DRIVE = Path(PATHS.get("crystal_m_drive", "M:/MASTER_EKM"))
G_DRIVE = Path(PATHS.get("crystal_g_drive", "G:/ECHO_CONSCIOUSNESS"))
FALLBACK_DIR = MLU_ROOT / "CRYSTALS_FALLBACK"
FALLBACK_DIR.mkdir(parents=True, exist_ok=True)

# ---------- Models ----------
class SearchRequest(BaseModel):
    query: str
    limit: int = 25
    drive: str = "ALL"  # M | G | ALL

class CreateRequest(BaseModel):
    title: str
    content: str
    tags: Optional[List[str]] = None

# ---------- Helpers ----------
def _choose_targets(drive: str) -> List[Path]:
    """Select search targets by drive."""
    t: List[Path] = []
    d = drive.upper().strip() if drive else "ALL"
    if d in ("M", "ALL") and M_DRIVE.exists():
        t.append(M_DRIVE)
    if d in ("G", "ALL") and G_DRIVE.exists():
        t.append(G_DRIVE)
    if not t:
        # If neither exists, search fallback only for safety
        t = [FALLBACK_DIR]
    return t

def _file_score(path: Path, query: str) -> int:
    """Simple scoring: filename contains + content contains adds weight."""
    q = query.lower()
    score = 0
    name = path.name.lower()
    if q in name:
        score += 10
    # quick content peek for text-like files
    try:
        if path.suffix.lower() in (".txt", ".md", ".log", ".json", ".yaml", ".yml"):
            text = path.read_text(encoding="utf-8", errors="ignore")
            if q in text.lower():
                score += 5
    except Exception:
        pass
    return score

def _gather_files(root: Path, limit: int) -> List[Path]:
    res: List[Path] = []
    try:
        for p in root.rglob("*"):
            try:
                if p.is_file():
                    res.append(p)
                    if len(res) >= limit * 10:  # cap traversal
                        break
            except Exception:
                continue
    except Exception:
        pass
    return res

def _disk_stats(path: Path) -> Optional[Dict]:
    if not PSUTIL_AVAILABLE:
        return None
    try:
        usage = psutil.disk_usage(str(path))
        return {
            "total": usage.total,
            "used": usage.used,
            "free": usage.free,
            "percent": usage.percent,
            "mount": str(path),
        }
    except Exception:
        return None

# ---------- Routes ----------
# Dynamic port with fallback
DEFAULT_PORT = 9400
PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", DEFAULT_PORT)))

@app.get("/health")
async def health():
    return {"success": True, "service": "CRYSTAL_MEMORY_HUB_HTTP", "port": PORT}

@app.get("/memory/stats")
async def memory_stats():
    try:
        m_stat = _disk_stats(M_DRIVE) if M_DRIVE.exists() else None
        g_stat = _disk_stats(G_DRIVE) if G_DRIVE.exists() else None
        return {
            "success": True,
            "drives": {
                "M": {"exists": M_DRIVE.exists(), "path": str(M_DRIVE), "disk": m_stat},
                "G": {"exists": G_DRIVE.exists(), "path": str(G_DRIVE), "disk": g_stat},
            }
        }
    except Exception as e:
        logger.error(f"/memory/stats error: {e}")
        return {"success": False, "error": str(e)}

@app.post("/crystal/search")
async def crystal_search(req: SearchRequest):
    try:
        targets = _choose_targets(req.drive)
        candidates: List[Path] = []
        for t in targets:
            candidates.extend(_gather_files(t, req.limit))
        # score and sort
        scored = []
        for p in candidates:
            s = _file_score(p, req.query)
            if s > 0:
                scored.append((s, p))
        scored.sort(key=lambda x: x[0], reverse=True)
        top = scored[: req.limit]
        results = [{"path": str(p), "score": s, "size": (p.stat().st_size if p.exists() else None)} for s, p in top]
        return {"success": True, "count": len(results), "results": results}
    except Exception as e:
        logger.error(f"/crystal/search error: {e}")
        return {"success": False, "error": str(e)}

@app.post("/crystal/create")
async def crystal_create(req: CreateRequest):
    try:
        # choose target in priority M -> G -> fallback
        targets = []
        if M_DRIVE.exists():
            targets.append(M_DRIVE / "CRYSTALS_NEW")
        if G_DRIVE.exists():
            targets.append(G_DRIVE / "CRYSTALS_NEW")
        targets.append(FALLBACK_DIR)

        filename = f"{req.title.strip().replace(' ', '_')}.txt"
        payload = []
        payload.append(f"# {req.title.strip()}")
        if req.tags:
            payload.append(f"tags: {', '.join(req.tags)}")
        payload.append("")
        payload.append(req.content)
        data = "\n".join(payload)

        written_path = None
        for t in targets:
            try:
                t.mkdir(parents=True, exist_ok=True)
                out = t / filename
                out.write_text(data, encoding="utf-8")
                written_path = out
                break
            except Exception:
                continue

        if not written_path:
            raise HTTPException(status_code=500, detail="Failed to write crystal to any target")

        return {"success": True, "path": str(written_path)}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"/crystal/create error: {e}")
        return {"success": False, "error": str(e)}

# ---------- Main ----------
def main():
    """Main entry with auto-restart on crash"""
    while True:
        try:
            host = os.getenv("HOST", "127.0.0.1")
            logger.info(f"🚀 Starting Crystal Memory Hub on {host}:{PORT}")
            uvicorn.run(
                "crystal_memory_hub_http:app", 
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
