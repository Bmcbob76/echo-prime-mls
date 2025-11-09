"""
🎖️ WINDOWS API ULTIMATE - Test Script
Tests the current implemented endpoints
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_endpoint(endpoint, method="GET", data=None):
    """Test a single endpoint"""
    try:
        url = f"{BASE_URL}{endpoint}"
        
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        else:
            print(f"❌ Unsupported method: {method}")
            return False
        
        if response.status_code == 200:
            result = response.json()
            if result.get('success', True):
                print(f"✅ {method} {endpoint} - Success")
                return True
            else:
                print(f"❌ {method} {endpoint} - API Error: {result.get('error', 'Unknown error')}")
                return False
        else:
            print(f"❌ {method} {endpoint} - HTTP {response.status_code}: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print(f"❌ {method} {endpoint} - Cannot connect to server. Is it running?")
        return False
    except Exception as e:
        print(f"❌ {method} {endpoint} - Exception: {e}")
        return False

def main():
    print("🎖️ WINDOWS API ULTIMATE - TEST SUITE")
    print("=" * 50)
    
    # Test Tier 0: Core System endpoints
    print("\n🔧 TIER 0: CORE SYSTEM ENDPOINTS")
    print("-" * 30)
    
    tier0_endpoints = [
        ("/health", "GET"),
        ("/api/endpoints", "GET"),
        ("/system/info", "GET"),
        ("/system/stats", "GET"),
        ("/system/uptime", "GET"),
        ("/system/environment", "GET"),
        ("/system/users", "GET"),
        ("/system/timezone", "GET"),
    ]
    
    tier0_success = 0
    for endpoint, method in tier0_endpoints:
        if test_endpoint(endpoint, method):
            tier0_success += 1
    
    # Test Tier 1: Process Management endpoints
    print("\n🔄 TIER 1: PROCESS MANAGEMENT ENDPOINTS")
    print("-" * 40)
    
    # Get a valid PID for testing (use current process)
    import psutil
    current_pid = psutil.Process().pid
    
    tier1_endpoints = [
        ("/process/list", "GET"),
        ("/process/list/detailed", "GET"),
        (f"/process/info/{current_pid}", "GET"),
        (f"/process/threads/{current_pid}", "GET"),
        (f"/process/memory/{current_pid}", "GET"),
        (f"/process/io/{current_pid}", "GET"),
        (f"/process/environment/{current_pid}", "GET"),
        (f"/process/children/{current_pid}", "GET"),
        (f"/process/parent/{current_pid}", "GET"),
    ]
    
    tier1_success = 0
    for endpoint, method in tier1_endpoints:
        if test_endpoint(endpoint, method):
            tier1_success += 1
    
    # Test shutdown endpoints (with delay=0 to cancel immediately)
    print("\n⚠️  TESTING SHUTDOWN ENDPOINTS (with cancel)")
    print("-" * 40)
    
    # Test shutdown with 0 delay (will cancel)
    test_endpoint("/system/shutdown?delay=0", "POST")
    test_endpoint("/system/restart?delay=0", "POST")
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    print(f"Tier 0 (Core System): {tier0_success}/{len(tier0_endpoints)} endpoints working")
    print(f"Tier 1 (Process Management): {tier1_success}/{len(tier1_endpoints)} endpoints working")
    print(f"Total: {tier0_success + tier1_success}/{len(tier0_endpoints) + len(tier1_endpoints)} endpoints working")
    
    # Check if server is healthy
    try:
        health_response = requests.get(f"{BASE_URL}/health")
        if health_response.status_code == 200:
            health_data = health_response.json()
            print(f"\n🏥 Server Health: {health_data.get('status', 'Unknown')}")
            print(f"📈 Endpoint Count: {health_data.get('endpoint_count', 'Unknown')}")
            print(f"⏱️  Server Uptime: {health_data.get('uptime', 'Unknown'):.2f} seconds")
        else:
            print("\n⚠️  Could not retrieve server health information")
    except:
        print("\n⚠️  Could not connect to server for health check")

if __name__ == "__main__":
    main()
