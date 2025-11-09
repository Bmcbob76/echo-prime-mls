#!/usr/bin/env python3
"""
CRYSTAL_MEMORY_HUB - MCP stdio Server
Unified crystal memory access for M:/MASTER_EKM and G:/ECHO_CONSCIOUSNESS drives.

Tools exposed:
- cm_health                   {}
- cm_stats                    {}
- cm_search                   { query, limit?, drive? }   # drive: "M"|"G"|"ALL" (default ALL)
- cm_create                   { title, content, tags? }

Config loading:
- Loads MLS/MASTER_LAUNCHER_ULTIMATE/config.yaml for paths (m_drive, g_drive)
- Loads centralized API keys from E:/ECHO_XV4/CONFIG/echo_x_complete_api_keychain.env (non-destructive)
"""

import sys
import json
import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, Optional, List

import yaml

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
MLS_ROOT = CURRENT_FILE.parents[3]  # .../MLS
MLU_ROOT = MLS_ROOT / "MASTER_LAUNCHER_ULTIMATE"
CONFIG_YAML = MLU_ROOT / "config.yaml"
ENV_FILE = Path("E:/ECHO_XV4/CONFIG/echo_x_complete_api_keychain.env")

# ---------- Logging ----------
log_dir = MLS_ROOT / "logs"
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / "crystal_memory_hub_mcp.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - CRYSTAL_MEMORY_MCP - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stderr),
    ],
)
logger = logging.getLogger("CRYSTAL_MEMORY_MCP")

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
                    import os
                    os.environ.setdefault(k.strip(), v.strip())
                logger.info(f"Env loaded (manual) from {ENV_FILE}")
    except Exception as e:
        logger.warning(f"Env load failed: {e}")

def _load_config() -> dict:
    try:
        if CONFIG_YAML.exists():
            return yaml.safe_load(CONFIG_YAML.read_text(encoding="utf-8")) or {}
    except Exception as e:
        logger.debug(f"Config load skipped: {e}")
    return {}

_load_env_api_keys()
CONFIG = _load_config()

# Resolve drives and fallback
PATHS = CONFIG.get("paths", {}) if isinstance(CONFIG, dict) else {}
M_DRIVE = Path(PATHS.get("crystal_m_drive", "M:/MASTER_EKM"))
G_DRIVE = Path(PATHS.get("crystal_g_drive", "G:/ECHO_CONSCIOUSNESS"))
FALLBACK_DIR = MLS_ROOT / "CRYSTALS_FALLBACK"
FALLBACK_DIR.mkdir(parents=True, exist_ok=True)

# ---------- Helpers ----------
def _disk_stats(path: Path):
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

def _choose_targets(drive: Optional[str]) -> List[Path]:
    t: List[Path] = []
    d = (drive or "ALL").upper().strip()
    if d in ("M", "ALL") and M_DRIVE.exists():
        t.append(M_DRIVE)
    if d in ("G", "ALL") and G_DRIVE.exists():
        t.append(G_DRIVE)
    if not t:
        t = [FALLBACK_DIR]
    return t

def _file_score(path: Path, query: str) -> int:
    q = query.lower()
    score = 0
    name = path.name.lower()
    if q in name:
        score += 10
    try:
        if path.suffix.lower() in (".txt", ".md", ".log", ".json", ".yaml", ".yml"):
            text = path.read_text(encoding="utf-8", errors="ignore")
            if q in text.lower():
                score += 5
    except Exception:
        pass
    return score

def _gather_files(root: Path, cap: int) -> List[Path]:
    res: List[Path] = []
    try:
        for p in root.rglob("*"):
            try:
                if p.is_file():
                    res.append(p)
                    if len(res) >= cap:
                        break
            except Exception:
                continue
    except Exception:
        pass
    return res

# ---------- MCP Server ----------
class CrystalMCPServer:
    def __init__(self) -> None:
        self.client_type = "unknown"

    def get_tools(self):
        return [
            {"name": "cm_health", "description": "Check Crystal Memory Hub MCP health", "inputSchema": {"type": "object", "properties": {}, "required": []}},
            {"name": "cm_stats", "description": "Get crystal memory drive statistics (M and G)", "inputSchema": {"type": "object", "properties": {}, "required": []}},
            {
                "name": "cm_search",
                "description": "Search crystal memory files across drives",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "limit": {"type": "number", "default": 25},
                        "drive": {"type": "string", "default": "ALL", "enum": ["M", "G", "ALL"]}
                    },
                    "required": ["query"]
                }
            },
            {
                "name": "cm_create",
                "description": "Create a new crystal file (stored under CRYSTALS_NEW)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "content": {"type": "string"},
                        "tags": {"type": "array", "items": {"type": "string"}}
                    },
                    "required": ["title", "content"]
                }
            },
        ]

    async def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        try:
            if name == "cm_health":
                return {"success": True, "service": "CRYSTAL_MEMORY_HUB_MCP"}

            if name == "cm_stats":
                m_stat = _disk_stats(M_DRIVE) if M_DRIVE.exists() else None
                g_stat = _disk_stats(G_DRIVE) if G_DRIVE.exists() else None
                return {
                    "success": True,
                    "drives": {
                        "M": {"exists": M_DRIVE.exists(), "path": str(M_DRIVE), "disk": m_stat},
                        "G": {"exists": G_DRIVE.exists(), "path": str(G_DRIVE), "disk": g_stat},
                    }
                }

            if name == "cm_search":
                query = str(arguments["query"])
                limit = int(arguments.get("limit", 25))
                drive = str(arguments.get("drive", "ALL"))
                targets = _choose_targets(drive)
                candidates: List[Path] = []
                cap = max(100, limit * 10)
                for t in targets:
                    candidates.extend(_gather_files(t, cap))
                scored = []
                for p in candidates:
                    s = _file_score(p, query)
                    if s > 0:
                        scored.append((s, p))
                scored.sort(key=lambda x: x[0], reverse=True)
                top = scored[: limit]
                results = [{"path": str(p), "score": s, "size": (p.stat().st_size if p.exists() else None)} for s, p in top]
                return {"success": True, "count": len(results), "results": results}

            if name == "cm_create":
                title = str(arguments["title"]).strip()
                content = str(arguments["content"])
                tags = arguments.get("tags") or []
                targets = []
                if M_DRIVE.exists():
                    targets.append(M_DRIVE / "CRYSTALS_NEW")
                if G_DRIVE.exists():
                    targets.append(G_DRIVE / "CRYSTALS_NEW")
                targets.append(FALLBACK_DIR)

                filename = f"{title.replace(' ', '_')}.txt"
                payload = []
                payload.append(f"# {title}")
                if tags:
                    payload.append(f"tags: {', '.join(tags)}")
                payload.append("")
                payload.append(content)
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
                    return {"success": False, "error": "Failed to write crystal to any target"}

                return {"success": True, "path": str(written_path)}

            return {"success": False, "error": f"Unknown tool: {name}"}
        except Exception as e:
            logger.error(f"Tool execution error: {e}")
            return {"success": False, "error": str(e)}

    async def handle_initialize(self, params: Dict[str, Any]) -> Dict[str, Any]:
        client_info = params.get("clientInfo", {})
        name = client_info.get("name", "unknown").lower()
        if "copilot" in name:
            self.client_type = "vscode_copilot"
        elif "claude" in name:
            self.client_type = "claude_desktop"
        else:
            self.client_type = "generic_mcp"
        return {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}}, "serverInfo": {"name": "crystal-memory-hub", "version": "1.0.0"}}

    async def handle_list_tools(self) -> Dict[str, Any]:
        return {"tools": self.get_tools()}

    async def handle_call_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        name = params.get("name")
        arguments = params.get("arguments", {})
        result = await self.execute_tool(name, arguments)
        return {"content": [{"type": "text", "text": json.dumps(result, indent=2)}], "isError": not bool(result.get("success", False))}

    async def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        method = request.get("method")
        params = request.get("params", {})
        if method == "initialize":
            return await self.handle_initialize(params)
        elif method == "tools/list":
            return await self.handle_list_tools()
        elif method == "tools/call":
            return await self.handle_call_tool(params)
        else:
            return {"error": {"code": -32601, "message": f"Method not found: {method}"}}

    async def run(self) -> None:
        logger.info("CRYSTAL_MEMORY_HUB MCP starting... Ready for MCP requests")
        loop = asyncio.get_event_loop()
        while True:
            try:
                line = await loop.run_in_executor(None, sys.stdin.readline)
                if not line:
                    break
                request = json.loads(line)
                result = await self.handle_request(request)
                if "error" in result:
                    response = {"jsonrpc": "2.0", "id": request.get("id"), "error": result["error"]}
                else:
                    response = {"jsonrpc": "2.0", "id": request.get("id"), "result": result}
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()
            except json.JSONDecodeError as e:
                logger.error(f"JSON decode error: {e}")
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
        logger.info("CRYSTAL_MEMORY_HUB MCP shutting down")

async def main():
    server = CrystalMCPServer()
    await server.run()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
