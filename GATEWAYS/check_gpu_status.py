"""
GPU STATUS DIAGNOSTIC - Authority Level 11.0
Verify both GTX 1080 and GTX 1650 are visible to PyTorch
"""

import os
os.environ['CUDA_VISIBLE_DEVICES'] = '0,1'

print("=" * 60)
print("  GPU VISIBILITY CHECK")
print("=" * 60)

# Check NVIDIA-SMI
print("\n1️⃣ NVIDIA-SMI Detection:")
try:
    import subprocess
    result = subprocess.run(['nvidia-smi', '--query-gpu=index,name,memory.total', '--format=csv,noheader'], 
                          capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        for line in result.stdout.strip().split('\n'):
            print(f"   ✅ {line}")
    else:
        print("   ❌ nvidia-smi failed")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Check PyTorch CUDA
print("\n2️⃣ PyTorch CUDA Detection:")
try:
    import torch
    print(f"   PyTorch version: {torch.__version__}")
    print(f"   CUDA available: {torch.cuda.is_available()}")
    print(f"   CUDA version: {torch.version.cuda}")
    print(f"   GPU count: {torch.cuda.device_count()}")
    
    if torch.cuda.is_available():
        for i in range(torch.cuda.device_count()):
            print(f"   ✅ GPU {i}: {torch.cuda.get_device_name(i)}")
            props = torch.cuda.get_device_properties(i)
            print(f"      Memory: {props.total_memory / 1024**3:.1f} GB")
    else:
        print("   ❌ No CUDA GPUs detected by PyTorch!")
        
except ImportError:
    print("   ❌ PyTorch not installed!")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Check FAISS GPU
print("\n3️⃣ FAISS GPU Detection:")
try:
    import faiss
    print(f"   FAISS version: {faiss.__version__ if hasattr(faiss, '__version__') else 'unknown'}")
    ngpus = faiss.get_num_gpus()
    print(f"   GPUs available to FAISS: {ngpus}")
    if ngpus > 0:
        for i in range(ngpus):
            print(f"   ✅ FAISS can use GPU {i}")
    else:
        print("   ⚠️ FAISS CPU-only mode")
except ImportError:
    print("   ⚠️ FAISS not installed")
except Exception as e:
    print(f"   ❌ Error: {e}")

# Test actual GPU allocation
print("\n4️⃣ GPU Allocation Test:")
try:
    import torch
    if torch.cuda.is_available() and torch.cuda.device_count() >= 2:
        print("   Testing GPU 0 (GTX 1080)...")
        x0 = torch.randn(1000, 1000, device='cuda:0')
        print(f"   ✅ GPU 0 allocated {x0.element_size() * x0.nelement() / 1024**2:.1f} MB")
        
        print("   Testing GPU 1 (GTX 1650)...")
        x1 = torch.randn(1000, 1000, device='cuda:1')
        print(f"   ✅ GPU 1 allocated {x1.element_size() * x1.nelement() / 1024**2:.1f} MB")
        
        del x0, x1
        torch.cuda.empty_cache()
        print("   ✅ Both GPUs working!")
    elif torch.cuda.is_available():
        print(f"   ⚠️ Only {torch.cuda.device_count()} GPU detected")
    else:
        print("   ❌ No CUDA available")
except Exception as e:
    print(f"   ❌ Allocation failed: {e}")

print("\n" + "=" * 60)
print("  DIAGNOSIS COMPLETE")
print("=" * 60)
