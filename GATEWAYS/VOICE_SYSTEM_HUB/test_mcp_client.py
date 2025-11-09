#!/usr/bin/env python3
import json
import subprocess
import sys
from pathlib import Path

"""
Simple MCP stdio test client for VOICE_SYSTEM_HUB.
Sends initialize, tools/list, and voice_stats calls and prints raw JSON-RPC responses.
"""

def send(p: subprocess.Popen, req: dict) -> dict:
    line = json.dumps(req)
    p.stdin.write(line + "\n")
    p.stdin.flush()
    out_line = p.stdout.readline().strip()
    try:
        resp = json.loads(out_line)
    except Exception:
        resp = {"parse_error": out_line}
    print(json.dumps(resp, indent=2))
    return resp

def main():
    server_path = Path(r"..\MLS\servers\GATEWAYS\VOICE_SYSTEM_HUB\voice_system_hub_mcp.py")
    cmd = [sys.executable, str(server_path)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, bufsize=1)
    try:
        send(p, {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"clientInfo":{"name":"test-client"}}})
        send(p, {"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}})
        send(p, {"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"voice_stats","arguments":{}}})
    finally:
        try:
            p.terminate()
        except Exception:
            pass

if __name__ == "__main__":
    main()
