#!/usr/bin/env python3
"""
VOICE_SYSTEM_HUB - Unified Voice Control Gateway (HTTP)
Commander Bobby Don McWilliams II - Authority Level 11.0

Purpose:
- Expose voice operations over HTTP for tooling (Copilot, dashboards)
- Delegate TTS to the central VoiceSystem from MASTER_LAUNCHER_ULTIMATE
- Safe to run in offline-beep mode if TTS disabled or ElevenLabs unavailable

HTTP Endpoints:
- GET  /health
- GET  /personalities
- GET  /cache
- POST /speak  (JSON: {"text": "...", "personality": "echo", "emotion": "neutral"})

Discovery:
- PORT variable is declared for auto-discovery parsing.
"""

import os
import sys
import yaml
import logging
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional

# HTTP server
try:
    from fastapi.middleware.cors import CORSMiddleware
    from fastapi import FastAPI, Body
    import uvicorn
except Exception as e:
    print("FastAPI/uvicorn not installed. Install with: pip install fastapi uvicorn")
    raise

# -----------------------------------------------------------------------------
# Constants and Logging
# -----------------------------------------------------------------------------
# Process naming
try:
    from setproctitle import setproctitle
    setproctitle("VoiceSystemHub_9402")
except ImportError:
    pass  # Optional dependency

# Dynamic port with fallback
DEFAULT_PORT = 9402
PORT = int(os.getenv("GATEWAY_PORT", os.getenv("PORT", DEFAULT_PORT)))
HOST = os.getenv("HOST", "0.0.0.0")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - VoiceSystemHubHTTP - %(levelname)s - %(message)s"
)
logger = logging.getLogger("VoiceSystemHubHTTP")

# -----------------------------------------------------------------------------
# Locate MASTER_LAUNCHER_ULTIMATE to reuse VoiceSystem
# servers/GATEWAYS/VOICE_SYSTEM_HUB/ -> up to MLS/, then join MASTER_LAUNCHER_ULTIMATE
# -----------------------------------------------------------------------------
FILE_DIR = Path(__file__).resolve().parent
MLS_DIR = FILE_DIR.parents[3] if len(FILE_DIR.parents) >= 4 else None  # .../MLS
if MLS_DIR and (MLS_DIR / "MASTER_LAUNCHER_ULTIMATE").exists():
    ML_ROOT = MLS_DIR / "MASTER_LAUNCHER_ULTIMATE"
else:
    # Fallback to absolute path from docs
    ML_ROOT = Path("E:/ECHO_XV4/MLS/MASTER_LAUNCHER_ULTIMATE")

if ML_ROOT.exists():
    sys.path.insert(0, str(ML_ROOT))
else:
    logger.warning(f"MASTER_LAUNCHER_ULTIMATE path not found at {ML_ROOT}; voice may not initialize.")

# Import VoiceSystem from central launcher
VoiceSystem = None
try:
    from voice.voice_controller import VoiceSystem as _VS
    VoiceSystem = _VS
except Exception as e:
    logger.warning(f"Failed to import VoiceSystem: {e}")

# -----------------------------------------------------------------------------
# Load shared config.yaml from MASTER_LAUNCHER_ULTIMATE
# -----------------------------------------------------------------------------
def load_shared_config() -> Dict[str, Any]:
    cfg_path = ML_ROOT / "config.yaml"
    if cfg_path.exists():
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                cfg = yaml.safe_load(f) or {}
                return cfg
        except Exception as e:
            logger.error(f"Failed to load config.yaml: {e}")
    # Minimal fallback
    return {
        "voice": {
            "enabled": True,
            "tts_enabled": True,
            "offline_fallback": True,
            "personalities": {
                "echo": {"id": "keDMh3sQlEXKM4EQxvvi"},
                "bree": {"id": "pzKXffibtCDxnrVO8d1U"},
                "c3po": {"id": "0UTDtgGGkpqERQn1s0YK"},
                "gs343": {"id": "yYE0Uoh3pKgbdSSii2XE"},
            },
        },
        "paths": {
            "audio_cache": "E:/ECHO_XV4/AUDIO/VOICE_CACHE",
            "ffmpeg": "H:/tools/audio/ffmpeg/bin/ffmpeg.exe",
            "crystal_m_drive": "M:/MASTER_EKM",
            "crystal_g_drive": "G:/ECHO_CONSCIOUSNESS",
        },
    }

CONFIG = load_shared_config()

# Optional centralized API keychain env
def load_env_from_config(cfg: Dict[str, Any]) -> None:
    try:
        api_keychain = Path(cfg.get("paths", {}).get("api_keychain", ""))
        if api_keychain and api_keychain.exists():
            try:
                from dotenv import load_dotenv
                load_dotenv(dotenv_path=str(api_keychain), override=False)
                logger.info(f"Env loaded from {api_keychain}")
            except Exception:
                # Fallback lightweight loader
                for line in api_keychain.read_text(encoding="utf-8").splitlines():
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())
                logger.info(f"Env loaded (manual) from {api_keychain}")
    except Exception as e:
        logger.debug(f"Env load skipped: {e}")

load_env_from_config(CONFIG)

# -----------------------------------------------------------------------------
# Initialize Voice Manager
# -----------------------------------------------------------------------------
class VoiceManager:
    def __init__(self, cfg: Dict[str, Any]):
        self.cfg = cfg
        self.voice_system = None
        self.personalities: Dict[str, Dict[str, Any]] = cfg.get("voice", {}).get("personalities", {}) or {}

        if VoiceSystem is None:
            logger.warning("VoiceSystem unavailable; endpoints will no-op with 200 and offline beep intent.")
            return

        try:
            self.voice_system = VoiceSystem(cfg)
            logger.info("VoiceSystem initialized for VOICE_SYSTEM_HUB HTTP gateway")
        except Exception as e:
            logger.error(f"VoiceSystem init failed: {e}")
            self.voice_system = None

    def list_personalities(self):
        return list(self.personalities.keys())

    async def speak(self, text: str, personality: str = "echo", emotion: Optional[str] = None) -> Dict[str, Any]:
        if not self.voice_system:
            logger.warning(f"(no-op) Would speak as {personality}: {text[:60]}...")
            return {"ok": True, "offline": True, "details": "VoiceSystem not initialized; no-op"}

        # emotion currently unused; placeholder for future mapping
        ok = await self.voice_system.speak(personality, text)
        stats = {}
        try:
            stats = self.voice_system.get_statistics()
        except Exception:
            stats = {}
        return {"ok": bool(ok), "offline": bool(self.voice_system.offline_mode), "stats": stats}

    def cache_status(self) -> Dict[str, Any]:
        if not self.voice_system:
            return {"cache_enabled": False, "cache_size": 0, "offline_mode": True}
        try:
            return self.voice_system.get_statistics()
        except Exception as e:
            logger.debug(f"cache_status error: {e}")
            return {"cache_enabled": True, "cache_size": 0, "offline_mode": True}

voice_manager = VoiceManager(CONFIG)

# -----------------------------------------------------------------------------
# FastAPI App and Endpoints
# -----------------------------------------------------------------------------
app = FastAPI(title="VOICE_SYSTEM_HUB", version="1.0.0")

# Enable CORS for Claude Web access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "VOICE_SYSTEM_HUB",
        "port": PORT,
        "voice_initialized": voice_manager.voice_system is not None,
        "offline_mode": (voice_manager.voice_system.offline_mode if voice_manager.voice_system else True),
    }

@app.get("/personalities")
async def personalities():
    return {"personalities": voice_manager.list_personalities()}

@app.get("/cache")
async def cache():
    return voice_manager.cache_status()

@app.post("/speak")
async def speak(payload: Dict[str, Any] = Body(...)):
    text = str(payload.get("text", "")).strip()
    personality = str(payload.get("personality", "echo")).strip().lower()
    emotion = payload.get("emotion")

    if not text:
        return {"ok": False, "error": "text is required"}

    if personality and personality not in voice_manager.list_personalities():
        # Allow unknown personality but log it; VoiceSystem will error or beep accordingly
        logger.warning(f"Unknown personality requested: {personality}")

    result = await voice_manager.speak(text=text, personality=personality or "echo", emotion=emotion)
    return result

# -----------------------------------------------------------------------------
# Main Entry
# -----------------------------------------------------------------------------
def main():
    """Main entry with auto-restart on crash"""
    while True:
        try:
            logger.info(f"🚀 Starting VOICE_SYSTEM_HUB HTTP on {HOST}:{PORT} ...")
            uvicorn.run(
                "voice_system_hub_http:app",
                host=HOST,
                port=PORT,
                reload=False,
                access_log=False
            )
        except Exception as e:
            logger.error(f"❌ Server crashed: {e}. Restarting in 5s...")
            time.sleep(5)

if __name__ == "__main__":
    main()
