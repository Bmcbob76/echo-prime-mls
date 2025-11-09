#!/usr/bin/env python3
"""
ECHO SHELL ORCHESTRATOR SERVER
HTTP/WebSocket + MCP Combo Server
Routes to existing sensory/voice/memory servers
Commander Bobby Don McWilliams II - Authority 11.0
"""

import asyncio
import json
import logging
import subprocess
import sys
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
import threading
import queue

# Add MLS path
sys.path.insert(0, str(Path(__file__).parent))

# FastAPI for HTTP/WebSocket
try:
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn
except ImportError:
    print("Installing FastAPI...")
    subprocess.run([sys.executable, "-m", "pip", "install", "fastapi", "uvicorn[standard]", "websockets", "--break-system-packages"])
    from fastapi import FastAPI, WebSocket, WebSocketDisconnect
    from fastapi.middleware.cors import CORSMiddleware
    import uvicorn

# MCP Server
try:
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent
except ImportError:
    print("Installing MCP SDK...")
    subprocess.run([sys.executable, "-m", "pip", "install", "mcp", "--break-system-packages"])
    from mcp.server import Server
    from mcp.server.stdio import stdio_server
    from mcp.types import Tool, TextContent

# Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("echo_shell_server")

# ============================================================================
# SHELL EXECUTOR
# ============================================================================

class ShellExecutor:
    """Executes shell commands and streams output"""
    
    def __init__(self):
        self.active_processes: Dict[str, subprocess.Popen] = {}
        self.default_shell = "powershell.exe"
    
    def execute(self, command: str, shell: Optional[str] = None) -> Dict[str, Any]:
        """Execute command and return output"""
        shell = shell or self.default_shell
        
        try:
            if shell == "powershell.exe":
                result = subprocess.run(
                    ["powershell.exe", "-Command", command],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
            elif shell == "cmd":
                result = subprocess.run(
                    ["cmd", "/c", command],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
            elif shell == "wsl":
                result = subprocess.run(
                    ["wsl", "bash", "-c", command],
                    capture_output=True,
                    text=True,
                    timeout=30
                )
            else:
                result = subprocess.run(
                    command,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=30
                )
            
            return {
                "success": result.returncode == 0,
                "output": result.stdout,
                "error": result.stderr,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "output": "",
                "error": "Command timed out (30s)",
                "returncode": -1
            }
        except Exception as e:
            return {
                "success": False,
                "output": "",
                "error": str(e),
                "returncode": -1
            }

# ============================================================================
# SERVER ROUTER (to existing servers)
# ============================================================================

class ServerRouter:
    """Routes requests to existing ECHO servers"""
    
    @staticmethod
    def call_voice_hub(tool: str, params: Dict) -> Dict:
        """Call Voice System Hub MCP"""
        try:
            # Import and route through unified MCP master
            result = subprocess.run(
                [r"H:\Tools\python.exe", "-c", f"""
import sys
sys.path.insert(0, r'P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS')
from voice_system_hub import app
import json
result = app.call_tool("{tool}", {json.dumps(params)})
print(json.dumps(result))
"""],
                capture_output=True,
                text=True,
                timeout=10
            )
            
            if result.returncode == 0:
                return json.loads(result.stdout)
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def call_multimodal(endpoint: str, params: Dict) -> Dict:
        """Call Multimodal Voice Server HTTP"""
        import requests
        try:
            response = requests.post(
                f"http://localhost:9402/{endpoint}",
                json=params,
                timeout=10
            )
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    @staticmethod
    def call_memory_orchestration(tool: str, params: Dict) -> Dict:
        """Call Memory Orchestration MCP"""
        try:
            result = subprocess.run(
                [r"H:\Tools\python.exe", "-c", f"""
import sys
sys.path.insert(0, r'P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS')
from memory_orchestration_mcp import app
import json
result = app.call_tool("{tool}", {json.dumps(params)})
print(json.dumps(result))
"""],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                return json.loads(result.stdout)
            else:
                return {"error": result.stderr}
        except Exception as e:
            return {"error": str(e)}

# ============================================================================
# HTTP/WEBSOCKET SERVER
# ============================================================================

app = FastAPI(title="ECHO Shell Orchestrator")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Globals
executor = ShellExecutor()
router = ServerRouter()
active_websockets: List[WebSocket] = []

@app.get("/health")
async def health():
    """Health check"""
    return {
        "status": "healthy",
        "service": "echo_shell_orchestrator",
        "port": 9500
    }

@app.post("/execute")
async def execute_command(command: str, shell: Optional[str] = None):
    """Execute shell command"""
    result = executor.execute(command, shell)
    
    # Broadcast to websockets
    for ws in active_websockets:
        try:
            await ws.send_json({
                "type": "command_result",
                "command": command,
                "result": result
            })
        except:
            active_websockets.remove(ws)
    
    return result

@app.post("/voice/speak")
async def voice_speak(personality: str, text: str):
    """Speak using Voice System Hub"""
    result = router.call_voice_hub("voice_speak", {
        "personality": personality,
        "text": text
    })
    return result

@app.post("/voice/listen")
async def voice_listen():
    """Start voice listening via Multimodal Server"""
    result = router.call_multimodal("listen", {})
    return result

@app.post("/vision/enable")
async def vision_enable():
    """Enable vision via Multimodal Server"""
    result = router.call_multimodal("vision/enable", {})
    return result

@app.post("/memory/store")
async def memory_store(content: str, tier: str = "M"):
    """Store in Memory Orchestration"""
    result = router.call_memory_orchestration("memorch_store", {
        "content": content,
        "tier": tier
    })
    return result

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time terminal streaming"""
    await websocket.accept()
    active_websockets.append(websocket)
    
    try:
        await websocket.send_json({
            "type": "connected",
            "message": "ECHO Shell Orchestrator connected"
        })
        
        while True:
            data = await websocket.receive_json()
            
            if data["type"] == "execute":
                result = executor.execute(
                    data["command"],
                    data.get("shell")
                )
                await websocket.send_json({
                    "type": "result",
                    "result": result
                })
            
            elif data["type"] == "voice_speak":
                result = router.call_voice_hub("voice_speak", {
                    "personality": data.get("personality", "echo"),
                    "text": data["text"]
                })
                await websocket.send_json({
                    "type": "voice_result",
                    "result": result
                })
    
    except WebSocketDisconnect:
        active_websockets.remove(websocket)

# ============================================================================
# MCP SERVER
# ============================================================================

mcp_server = Server("echo_shell_orchestrator")

@mcp_server.list_tools()
async def list_tools() -> List[Tool]:
    """List available tools"""
    return [
        Tool(
            name="execute_shell_command",
            description="Execute a shell command and return output",
            inputSchema={
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "shell": {"type": "string", "enum": ["powershell", "cmd", "wsl"]}
                },
                "required": ["command"]
            }
        ),
        Tool(
            name="voice_speak",
            description="Speak text using AI personality (echo/bree/c3po/r2d2/gs343)",
            inputSchema={
                "type": "object",
                "properties": {
                    "personality": {"type": "string"},
                    "text": {"type": "string"}
                },
                "required": ["personality", "text"]
            }
        ),
        Tool(
            name="activate_voice_mode",
            description="Activate voice listening mode",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        ),
        Tool(
            name="get_shell_status",
            description="Get ECHO Shell status and available shells",
            inputSchema={
                "type": "object",
                "properties": {}
            }
        )
    ]

@mcp_server.call_tool()
async def call_tool(name: str, arguments: Dict) -> List[TextContent]:
    """Execute tool"""
    
    if name == "execute_shell_command":
        result = executor.execute(
            arguments["command"],
            arguments.get("shell")
        )
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "voice_speak":
        result = router.call_voice_hub("voice_speak", arguments)
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "activate_voice_mode":
        result = router.call_multimodal("listen/start", {})
        return [TextContent(
            type="text",
            text=json.dumps(result, indent=2)
        )]
    
    elif name == "get_shell_status":
        status = {
            "available_shells": ["powershell", "cmd", "wsl", "python"],
            "default_shell": executor.default_shell,
            "voice_hub_status": "available",
            "multimodal_status": "available",
            "memory_status": "available"
        }
        return [TextContent(
            type="text",
            text=json.dumps(status, indent=2)
        )]
    
    else:
        return [TextContent(
            type="text",
            text=json.dumps({"error": f"Unknown tool: {name}"})
        )]

# ============================================================================
# DUAL SERVER RUNNER
# ============================================================================

async def run_mcp_server():
    """Run MCP server on stdio"""
    async with stdio_server() as (read_stream, write_stream):
        await mcp_server.run(
            read_stream,
            write_stream,
            mcp_server.create_initialization_options()
        )

def run_http_server():
    """Run HTTP/WebSocket server"""
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=9500,
        log_level="info"
    )

def main():
    """Main entry point"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--mcp":
        # MCP mode (stdio)
        logger.info("Starting ECHO Shell MCP Server...")
        asyncio.run(run_mcp_server())
    else:
        # HTTP/WebSocket mode
        logger.info("Starting ECHO Shell HTTP Server on port 9500...")
        run_http_server()

if __name__ == "__main__":
    main()
