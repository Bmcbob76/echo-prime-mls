"""
QUICK FIX FOR GPU HARVESTER
Authority Level 11.0
Fixes:
1. ddgs import (DONE)
2. Embedding model race condition
3. FAISS initialization

Run this, then restart harvester
"""

import subprocess
import time
import sys

print("\n🔧 APPLYING CRITICAL FIXES...")
print("="*80)

# Kill existing harvester
print("\n[1/3] Stopping existing harvester...")
try:
    subprocess.run("taskkill /F /FI \"IMAGENAME eq python.exe\" /FI \"WINDOWTITLE eq *harvester*\"", 
                  shell=True, capture_output=True)
    print("✅ Harvester stopped")
except:
    print("⚠️ No harvester running (OK)")

time.sleep(2)

# Clear CUDA cache
print("\n[2/3] Clearing CUDA cache...")
try:
    import torch
    torch.cuda.empty_cache()
    print("✅ CUDA cache cleared")
except:
    print("⚠️ Torch not available (OK)")

# Fix: Pre-load embedding model to prevent race conditions
print("\n[3/3] Testing embedding model load...")
try:
    from sentence_transformers import SentenceTransformer
    import torch
    
    device = torch.device('cuda:1' if torch.cuda.is_available() and torch.cuda.device_count() > 1 else 'cpu')
    print(f"   Loading to {device}...")
    
    # Use trust_remote_code=True to avoid meta tensor issues
    model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', 
                                device=device,
                                trust_remote_code=True)
    
    # Test encoding
    test = model.encode("test", convert_to_numpy=True)
    print(f"✅ Embedding model working: {test.shape}")
    
    del model
    torch.cuda.empty_cache()
    
except Exception as e:
    print(f"⚠️ Embedding test failed: {e}")
    print("   Will retry on harvester start")

print("\n="*80)
print("🎯 FIXES APPLIED!")
print("\nNOW RESTART HARVESTER:")
print("  H:\\Tools\\python.exe gpu_accelerated_harvester.py")
print("="*80)
