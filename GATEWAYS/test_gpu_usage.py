"""
GPU UTILIZATION TEST - Authority 11.0
Test both GPUs with actual harvester workload
"""

import sys
import os

# Set GPU env before imports
os.environ['CUDA_VISIBLE_DEVICES'] = '0,1'
os.environ['CUDA_LAUNCH_BLOCKING'] = '0'
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:512'

print("=" * 70)
print("  GPU UTILIZATION TEST")
print("=" * 70)

# Import harvester
sys.path.insert(0, 'P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS')
from gpu_accelerated_harvester import GPUHarvester

print("\n1️⃣ Initializing harvester...")
try:
    harvester = GPUHarvester(target_ekms=10, gpu_workers=2)
    print("✅ Harvester initialized")
except Exception as e:
    print(f"❌ Init failed: {e}")
    sys.exit(1)

print("\n2️⃣ Testing GTX 1650 (CUDA:0) - Embedding Generation...")
try:
    test_text = "This is a test of the GPU-accelerated embedding system using the GTX 1650 graphics card."
    embedding = harvester.generate_embedding(test_text)
    if embedding:
        print(f"✅ GTX 1650 generated embedding: {len(embedding)} dimensions")
    else:
        print("❌ Embedding generation failed")
except Exception as e:
    print(f"❌ GTX 1650 test failed: {e}")

print("\n3️⃣ Testing GTX 1080 (CUDA:1) - Quality Scoring...")
try:
    if harvester.quality_scorer:
        test_ekm = """
# Neural Network Optimization

Neural networks require careful optimization of hyperparameters including learning rate, 
batch size, and network architecture. Key techniques include:

1. Adam optimizer with learning rate scheduling
2. Batch normalization for training stability
3. Dropout for regularization
"""
        tier, confidence = harvester.score_quality(test_ekm)
        print(f"✅ GTX 1080 scored EKM: {tier} (confidence: {confidence:.2f})")
    else:
        print("⚠️ Quality scorer not loaded (expected if dependencies missing)")
except Exception as e:
    print(f"❌ GTX 1080 test failed: {e}")

print("\n4️⃣ Testing GTX 1080 (CUDA:1) - FAISS Duplicate Detection...")
try:
    if harvester.faiss_index:
        import numpy as np
        test_emb = np.random.rand(384).astype('float32')
        is_dup, similarity, dup_id = harvester.check_duplicate(test_emb)
        print(f"✅ GTX 1080 FAISS check: duplicate={is_dup}, similarity={similarity:.3f}")
    else:
        print("⚠️ FAISS not loaded (expected if faiss-gpu missing)")
except Exception as e:
    print(f"❌ FAISS test failed: {e}")

print("\n5️⃣ GPU Status Check...")
try:
    import subprocess
    result = subprocess.run(['nvidia-smi', '--query-gpu=index,name,memory.used,utilization.gpu', 
                           '--format=csv,noheader,nounits'], 
                          capture_output=True, text=True, timeout=5)
    if result.returncode == 0:
        print("GPU Status:")
        for line in result.stdout.strip().split('\n'):
            parts = line.split(', ')
            if len(parts) >= 4:
                idx, name, mem, util = parts[0], parts[1], parts[2], parts[3]
                print(f"  GPU {idx} ({name}): {mem}MB used, {util}% utilized")
except Exception as e:
    print(f"⚠️ nvidia-smi check failed: {e}")

print("\n" + "=" * 70)
print("  TEST COMPLETE")
print("=" * 70)
print("\n✅ EXPECTED: Both GPUs show utilization")
print("   - GPU 0 (GTX 1650): Embedding generation")
print("   - GPU 1 (GTX 1080): FAISS + Quality scoring")
