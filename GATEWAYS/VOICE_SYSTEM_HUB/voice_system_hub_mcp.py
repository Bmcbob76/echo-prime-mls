#!/usr/bin/env python3
"""
VOICE_SYSTEM_HUB - MCP stdio Server
Thin JSON-RPC (MCP) wrapper around MASTER LAUNCHER voice_controller.py

Tools exposed:
- voice_health                 {}
- voice_stats                  {}
- voice_speak                  { personality, text?, force?, context? }
- voice_r2d2                   { context?, force? }
- voice_set_bree_level         { level }
- voice_reset_c3po             {}

Config loading:
- Loads MLS/MASTER_LAUNCHER_ULTIMATE/config.yaml
- Builds a single shared VoiceSystem instance

Run (Claude Desktop MCP):
  command: python
  args: ["E:\\ECHO_XV4\\MLS\\servers\\GATEWAYS\\VOICE_SYSTEM_HUB\\voice_system_hub_mcp.py"]
"""

import sys
import json
import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

# Optional env loader (E:\ECHO_XV4\CONFIG\echo_x_complete_api_keychain.env)
try:
    from dotenv import load_dotenv
    DOTENV_AVAILABLE = True
except Exception:
    DOTENV_AVAILABLE = False

# ---------- Paths and Imports ----------
CURRENT_FILE = Path(__file__).resolve()
MLS_ROOT = CURRENT_FILE.parents[3]  # .../MLS_CLEAN
VOICE_DIR = MLS_ROOT / "voice"
CONFIG_YAML = MLS_ROOT / "config.yaml"

# Make voice_controller importable
import sys as _sys
_sys.path.insert(0, str(VOICE_DIR))

try:
    from voice_controller import VoiceSystem  # type: ignore
except Exception as e:
    raise RuntimeError(f"Failed to import voice_controller from {VOICE_DIR}: {e}")

# ---------- Logging ----------
log_dir = MLS_ROOT / "logs"
log_dir.mkdir(parents=True, exist_ok=True)
log_file = log_dir / "voice_system_hub_mcp.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - VOICE_SYSTEM_HUB_MCP - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file, encoding="utf-8"),
        logging.StreamHandler(sys.stderr),
    ],
)
logger = logging.getLogger("VOICE_SYSTEM_HUB_MCP")

ENV_FILE = Path("E:/ECHO_XV4/CONFIG/echo_x_complete_api_keychain.env")

def _load_env_api_keys():
    """Load centralized API keys/env from the CONFIG keychain file (non-destructive)."""
    try:
        if ENV_FILE.exists():
            if DOTENV_AVAILABLE:
                load_dotenv(dotenv_path=str(ENV_FILE), override=False)
                logger.info(f"Env loaded from {ENV_FILE}")
            else:
                # Minimal parser: KEY=VALUE per line; ignore comments/empties
                for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    import os
                    os.environ.setdefault(k.strip(), v.strip())
                logger.info(f"Env loaded (manual) from {ENV_FILE}")
        else:
            logger.warning(f"Env file not found: {ENV_FILE}")
    except Exception as e:
        logger.warning(f"Env load failed: {e}")

# ---------- Voice System Lifecycle ----------
_voice: Optional[VoiceSystem] = None
_voice_lock = asyncio.Lock()

def _load_config() -> dict:
    if not CONFIG_YAML.exists():
        raise FileNotFoundError(f"Config YAML not found: {CONFIG_YAML}")
    with CONFIG_YAML.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

async def _get_voice() -> VoiceSystem:
    global _voice
    if _voice is None:
        async with _voice_lock:
            if _voice is None:
                cfg = _load_config()
                _load_env_api_keys()
                _voice = VoiceSystem(cfg)
                logger.info("VoiceSystem initialized in MCP server")
    return _voice

# ---------- MCP Server ----------
class VoiceMCPServer:
    def __init__(self) -> None:
        self.client_type = "unknown"

    def get_tools(self) -> list[Dict[str, Any]]:
        return [
            {
                "name": "voice_health",
                "description": "Check Voice System Hub health",
                "inputSchema": {"type": "object", "properties": {}, "required": []},
            },
            {
                "name": "voice_stats",
                "description": "Get voice system statistics and cache info",
                "inputSchema": {"type": "object", "properties": {}, "required": []},
            },
            {
                "name": "voice_speak",
                "description": "Speak text using a personality (echo|bree|c3po|r2d2|gs343). Use 'context' for r2d2.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "personality": {"type": "string", "description": "echo|bree|c3po|r2d2|gs343"},
                        "text": {"anyOf": [{"type": "string"}, {"type": "null"}], "description": "Text to speak (not required for r2d2)"},
                        "force": {"type": "boolean", "description": "Force regenerate audio even if cached", "default": False},
                        "context": {"anyOf": [{"type": "string"}, {"type": "null"}], "description": "For r2d2: success|error|launch|crash|greeting"}
                    },
                    "required": ["personality"]
                },
            },
            {
                "name": "voice_r2d2",
                "description": "Play an R2D2 sound with optional context",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "context": {"anyOf": [{"type": "string"}, {"type": "null"}], "description": "success|error|launch|crash|greeting", "default": "greeting"},
                        "force": {"type": "boolean", "description": "Force regenerate audio", "default": False}
                    },
                    "required": []
                },
            },
            {
                "name": "voice_set_bree_level",
                "description": "Set Bree censorship level (0-15, 15=UNLEASHED)",
                "inputSchema": {
                    "type": "object",
                    "properties": {"level": {"type": "number", "description": "Level 0-15"}},
                    "required": ["level"]
                },
            },
            {
                "name": "voice_reset_c3po",
                "description": "Reset C3PO jealousy counters",
                "inputSchema": {"type": "object", "properties": {}, "required": []},
            },
        ]

    async def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        v = await _get_voice()

        try:
            if name == "voice_health":
                return {"success": True, "service": "VOICE_SYSTEM_HUB_MCP"}

            if name == "voice_stats":
                return {"success": True, "stats": v.get_statistics()}

            if name == "voice_set_bree_level":
                level = int(arguments["level"])
                v.set_bree_level(level)
                return {"success": True, "bree_level": level}

            if name == "voice_reset_c3po":
                v.reset_c3po_jealousy()
                return {"success": True}

            if name == "voice_r2d2":
                ctx = str(arguments.get("context", "greeting"))
                force = bool(arguments.get("force", False))
                ok = await v.speak("r2d2", ctx, force_regenerate=force)
                return {"success": bool(ok)}

            if name == "voice_speak":
                personality = str(arguments.get("personality", "")).lower().strip()
                if personality not in {"echo", "bree", "c3po", "r2d2", "gs343"}:
                    return {"success": False, "error": "Invalid personality. Use: echo|bree|c3po|r2d2|gs343"}

                force = bool(arguments.get("force", False))
                if personality == "r2d2":
                    ctx = str(arguments.get("context", "greeting"))
                    ok = await v.speak("r2d2", ctx, force_regenerate=force)
                else:
                    text = arguments.get("text")
                    if not text:
                        return {"success": False, "error": "Field 'text' is required for non-R2D2 personalities"}
                    ok = await v.speak(personality, str(text), force_regenerate=force)

                return {"success": bool(ok)}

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

        logger.info(f"MCP initialize from: {self.client_type}")

        return {
            "protocolVersion": "2024-11-05",
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "voice-system-hub", "version": "1.0.0"},
        }

    async def handle_list_tools(self) -> Dict[str, Any]:
        return {"tools": self.get_tools()}

    async def handle_call_tool(self, params: Dict[str, Any]) -> Dict[str, Any]:
        name = params.get("name")
        arguments = params.get("arguments", {})
        logger.info(f"Tool call: {name}")

        result = await self.execute_tool(name, arguments)
        content_text = json.dumps(result, indent=2)

        return {"content": [{"type": "text", "text": content_text}], "isError": not bool(result.get("success", False))}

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
        logger.info("VOICE_SYSTEM_HUB MCP starting... Ready for MCP requests")
        loop = asyncio.get_event_loop()

        while True:
            try:
                line = await loop.run_in_executor(None, sys.stdin.readline)
                if not line:
                    break

                request = json.loads(line)
                req_id = request.get("id")
                if req_id is not None:
                    req_id = str(req_id)
                result = await self.handle_request(request)

                if "error" in result:
                    response = {"jsonrpc": "2.0", "id": req_id, "error": result["error"]}
                else:
                    response = {"jsonrpc": "2.0", "id": req_id, "result": result}

                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()

            except json.JSONDecodeError as e:
                logger.error(f"JSON decode error: {e}")
            except Exception as e:
                logger.error(f"Error in main loop: {e}")

        logger.info("VOICE_SYSTEM_HUB MCP shutting down")


async def main():
    server = VoiceMCPServer()
    await server.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
