"""
🎖️ GPU INFERENCE API SERVER - ECHO_XV4 SYSTEM
Authority Level: 11.0
Commander: Bobby Don McWilliams II

Flask API server that exposes GPU inference capabilities to ECHO_XV4 ecosystem.
Wraps gpu_inference_client.py with REST API endpoints.

Location: E:\ECHO_XV4\MLS\servers\gpu_inference_server.py
Port: 8070
"""

import sys
import os
from flask import Flask, request, jsonify, Response, stream_with_context
from flask_cors import CORS
import json
import time
import asyncio
from concurrent.futures import ThreadPoolExecutor

# Add to path
sys.path.insert(0, r"E:\GS343\FOUNDATION")
sys.path.insert(0, r"E:\ECHO_XV4\MLS\servers")

try:
    from gs343_foundation_core import GS343UniversalFoundation
except Exception:
    class GS343UniversalFoundation:
        def __init__(self, name: str, authority_level: float = 0.0):
            self.name = name
            self.authority_level = authority_level
        def log_event(self, event: str, detail: str = ""):
            print(f"[GS343:{event}] {detail}")

try:
    from phoenix_auto_heal import PhoenixAutoHeal
except Exception:
    class PhoenixAutoHeal:
        def __init__(self, name: str, authority_level: float = 0.0):
            self.name = name
            self.authority_level = authority_level
        def start_monitoring(self):
            pass
        def stop_monitoring(self):
            pass
from gpu_inference_client import GPUInferenceClient, GPUServerConfig
from ollama_mcp_bridge import OllamaMCPBridge, initialize_bridge


# Initialize Flask
app = Flask(__name__)
CORS(app)

# Initialize GS343 & Phoenix
gs343 = GS343UniversalFoundation("GPUInferenceServer", authority_level=11.0)
phoenix = PhoenixAutoHeal("GPUInferenceServer", authority_level=11.0)

# Initialize GPU client (will be set on first request)
gpu_client = None

# Initialize MCP bridge (will be set on startup)
mcp_bridge = None
executor = ThreadPoolExecutor(max_workers=4)


def get_gpu_client():
    """Get or initialize GPU client (honors env and auto-reloads if target changes)"""
    global gpu_client
    # Resolve desired target from env; support wrapper-provided vars as fallback
    env_host = os.environ.get("GPU_SERVER_HOST") or os.environ.get("WRAPPER_GPU_SERVER_HOST") or "192.168.1.100"
    env_port = int(os.environ.get("GPU_SERVER_PORT") or os.environ.get("WRAPPER_GPU_SERVER_PORT") or "11434")
    env_model = os.environ.get("GPU_MODEL", "mixtral:8x7b-instruct-v0.1-q4_K_M")
    # Initialize or rotate client if mismatch
    if gpu_client is None or getattr(gpu_client, "config", None) is None or gpu_client.config.host != env_host or int(gpu_client.config.port) != env_port:
        config = GPUServerConfig(
            host=env_host,
            port=env_port,
            model=env_model
        )
        try:
            # Attempt graceful shutdown of any prior client
            if gpu_client and hasattr(gpu_client, "shutdown"):
                gpu_client.shutdown()
        except Exception:
            pass
        gpu_client = GPUInferenceClient(config)
        try:
            gs343.log_event("gpu_target_set", f"GPU target: {config.base_url}")
        except Exception:
            pass
    return gpu_client


@app.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    try:
        client = get_gpu_client()
        gpu_health = client.health_check()
        
        return jsonify({
            "status": "healthy",
            "service": "GPU Inference API Server",
            "port": 8070,
            "gpu_server": gpu_health,
            "timestamp": time.time()
        })
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e),
            "timestamp": time.time()
        }), 500


@app.route('/api/generate', methods=['POST'])
def generate():
    """
    Generate text from prompt
    
    POST /api/generate
    {
        "prompt": "Your prompt here",
        "model": "mixtral:8x7b-instruct-v0.1-q4_K_M",  // optional
        "system": "System prompt",  // optional
        "temperature": 0.7,  // optional
        "max_tokens": 2000,  // optional
        "stream": false  // optional
    }
    """
    try:
        data = request.json
        
        if not data or 'prompt' not in data:
            return jsonify({"error": "Missing 'prompt' in request"}), 400
        
        client = get_gpu_client()
        
        if data.get('stream', False):
            def generate_stream():
                # This is a simplified streaming approach
                # For full streaming, you'd need to modify the client
                result = client.generate(
                    prompt=data['prompt'],
                    model=data.get('model'),
                    system=data.get('system'),
                    temperature=data.get('temperature', 0.7),
                    max_tokens=data.get('max_tokens'),
                    stream=False  # Handle streaming differently
                )
                yield json.dumps(result)
            
            return Response(
                stream_with_context(generate_stream()),
                mimetype='application/json'
            )
        else:
            result = client.generate(
                prompt=data['prompt'],
                model=data.get('model'),
                system=data.get('system'),
                temperature=data.get('temperature', 0.7),
                max_tokens=data.get('max_tokens'),
                stream=False
            )
            
            gs343.log_event("generation_success", f"Generated {len(result.get('response', ''))} chars")
            return jsonify(result)
            
    except Exception as e:
        gs343.log_event("generation_error", str(e))
        return jsonify({"error": str(e)}), 500


@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Chat endpoint (multi-turn conversation)
    
    POST /api/chat
    {
        "messages": [
            {"role": "system", "content": "You are helpful"},
            {"role": "user", "content": "Hello!"}
        ],
        "model": "mixtral:8x7b-instruct-v0.1-q4_K_M",  // optional
        "temperature": 0.7,  // optional
        "stream": false  // optional
    }
    """
    try:
        data = request.json
        
        if not data or 'messages' not in data:
            return jsonify({"error": "Missing 'messages' in request"}), 400
        
        client = get_gpu_client()
        
        result = client.chat(
            messages=data['messages'],
            model=data.get('model'),
            temperature=data.get('temperature', 0.7),
            stream=data.get('stream', False)
        )
        
        gs343.log_event("chat_success", "Chat completed")
        return jsonify(result)
        
    except Exception as e:
        gs343.log_event("chat_error", str(e))
        return jsonify({"error": str(e)}), 500


@app.route('/api/models', methods=['GET'])
def list_models():
    """List available models"""
    try:
        client = get_gpu_client()
        models = client.list_models()
        
        return jsonify({
            "models": models,
            "count": len(models)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/mcp/tools', methods=['GET'])
def list_mcp_tools():
    """List available MCP tools"""
    global mcp_bridge
    
    try:
        if not mcp_bridge:
            return jsonify({"error": "MCP bridge not initialized"}), 500
        
        tools = mcp_bridge.get_ollama_tools()
        
        return jsonify({
            "tools": tools,
            "count": len(tools),
            "servers": list(mcp_bridge.servers.keys())
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current server configuration"""
    try:
        client = get_gpu_client()
        config = client.config
        # Capture current env for diagnostics
        env_host = os.environ.get("GPU_SERVER_HOST") or os.environ.get("WRAPPER_GPU_SERVER_HOST")
        env_port = os.environ.get("GPU_SERVER_PORT") or os.environ.get("WRAPPER_GPU_SERVER_PORT")
        
        return jsonify({
            "host": config.host,
            "port": config.port,
            "model": config.model,
            "timeout": config.timeout,
            "base_url": config.base_url,
            "env_host": env_host,
            "env_port": env_port
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/generate_with_mcp', methods=['POST'])
def generate_with_mcp():
    """
    Generate with MCP tool calling support
    
    POST /api/generate_with_mcp
    {
        "prompt": "Your prompt here",
        "system": "System prompt",  // optional
        "max_tool_calls": 5  // optional, default 5
    }
    """
    global mcp_bridge
    
    try:
        data = request.json
        
        if not data or 'prompt' not in data:
            return jsonify({"error": "Missing 'prompt' in request"}), 400
        
        if not mcp_bridge:
            return jsonify({"error": "MCP bridge not initialized"}), 500
        
        client = get_gpu_client()
        max_iterations = data.get('max_tool_calls', 5)
        
        # Build messages
        messages = []
        if data.get('system'):
            messages.append({"role": "system", "content": data['system']})
        messages.append({"role": "user", "content": data['prompt']})
        
        # Get available tools
        tools = mcp_bridge.get_ollama_tools()
        
        # Tool calling loop
        for iteration in range(max_iterations):
            # Generate with tools
            result = client.chat(
                messages=messages,
                tools=tools if iteration == 0 else None,  # Only send tools on first call
                temperature=0.7
            )
            
            # Check if model wants to call tools
            message = result.get('message', {})
            tool_calls = message.get('tool_calls', [])
            
            if not tool_calls:
                # No more tool calls, return final response
                return jsonify({
                    "response": message.get('content', ''),
                    "tool_calls_made": iteration,
                    "success": True
                })
            
            # Execute tool calls
            messages.append(message)  # Add assistant message
            
            for tool_call in tool_calls:
                tool_name = tool_call['function']['name']
                arguments = json.loads(tool_call['function']['arguments'])
                
                # Execute via MCP bridge (async in sync context)
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                tool_result = loop.run_until_complete(
                    mcp_bridge.execute_tool(tool_name, arguments)
                )
                loop.close()
                
                # Add tool result to messages
                messages.append({
                    "role": "tool",
                    "content": json.dumps(tool_result),
                    "tool_call_id": tool_call.get('id', '')
                })
        
        # Max iterations reached
        return jsonify({
            "response": "Max tool call iterations reached",
            "tool_calls_made": max_iterations,
            "success": False
        })
        
    except Exception as e:
        gs343.log_event("mcp_generation_error", str(e))
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    print("🎖️ GPU INFERENCE API SERVER - ECHO_XV4")
    print("=" * 60)
    print(f"Authority Level: 11.0")
    print(f"Port: 8070")
    print(f"GPU Server: {os.environ.get('GPU_SERVER_HOST', '192.168.1.100')}")
    print("=" * 60)
    
    # Initialize MCP bridge (guarded; continue even if MCP fails)
    print("\n🔧 Initializing MCP Bridge...")
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        mcp_bridge = loop.run_until_complete(initialize_bridge())
        print(f"✅ MCP Bridge ready with {len(mcp_bridge.available_tools)} tools")
    except Exception as e:
        mcp_bridge = None
        print(f"⚠️ MCP Bridge initialization failed: {e}. Continuing without MCP tools.")
    
    # Start Phoenix monitoring
    phoenix.start_monitoring()
    
    try:
        # Run server
        app.run(
            host='0.0.0.0',
            port=8070,
            debug=True,
            use_reloader=False
        )
    finally:
        # Cleanup
        print("\n🛑 Shutting down...")
        if gpu_client:
            gpu_client.shutdown()
        if mcp_bridge:
            loop.run_until_complete(mcp_bridge.shutdown())
        loop.close()
        phoenix.stop_monitoring()
        print("✅ Server shutdown complete")
