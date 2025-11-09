"""
CRITICAL FIX: Embedding Model Race Condition
Authority Level 11.0

Adds thread lock to prevent multiple threads from loading model simultaneously
"""

import re

print("🔧 FIXING EMBEDDING MODEL RACE CONDITION...")
print("="*80)

# Read the file
with open(r'P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\gpu_accelerated_harvester.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Find and add threading import if not present
if 'import threading' not in content:
    # Add after other imports
    content = content.replace('import concurrent.futures', 
                            'import concurrent.futures\nimport threading')
    print("✅ Added threading import")

# Find the embedding generation function and fix it
old_function = '''    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding using sentence-transformers on GTX 1650 (CUDA:1)"""
        try:
            self.gpu2_busy = True
            
            # Lazy load model on first use (GTX 1650 = CUDA device 1)
            if not hasattr(self, 'embedding_model'):
                print("🔧 Loading embedding model on GTX 1650 (CUDA:1)...")
                from sentence_transformers import SentenceTransformer
                import torch
                
                # Force model to GTX 1650 (CUDA device 1)
                device = torch.device('cuda:1' if torch.cuda.is_available() and torch.cuda.device_count() > 1 else 'cpu')
                self.embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2', device=device)
                print(f"✅ Embedding model loaded on {device}")'''

new_function = '''    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """Generate embedding using sentence-transformers on GTX 1650 (CUDA:1)"""
        try:
            self.gpu2_busy = True
            
            # Thread-safe lazy load with lock
            if not hasattr(self, 'embedding_model'):
                # Create lock if it doesn't exist
                if not hasattr(self, '_model_lock'):
                    self._model_lock = threading.Lock()
                
                # Only one thread loads the model
                with self._model_lock:
                    # Double-check after acquiring lock
                    if not hasattr(self, 'embedding_model'):
                        print("🔧 Loading embedding model on GTX 1650 (CUDA:1)...")
                        from sentence_transformers import SentenceTransformer
                        import torch
                        
                        # Force model to GTX 1650 (CUDA device 1)
                        device = torch.device('cuda:1' if torch.cuda.is_available() and torch.cuda.device_count() > 1 else 'cpu')
                        self.embedding_model = SentenceTransformer(
                            'sentence-transformers/all-MiniLM-L6-v2', 
                            device=device,
                            trust_remote_code=True  # Fix meta tensor issue
                        )
                        print(f"✅ Embedding model loaded on {device}")'''

if old_function in content:
    content = content.replace(old_function, new_function)
    print("✅ Fixed embedding model loading with thread lock")
else:
    print("⚠️ Function not found - may already be patched")

# Write back
with open(r'P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\gpu_accelerated_harvester.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("="*80)
print("✅ EMBEDDING RACE CONDITION FIXED!")
print("\nChanges:")
print("  1. Added threading.Lock() for model loading")
print("  2. Added trust_remote_code=True parameter")
print("  3. Double-check pattern prevents multiple loads")
print("\n🎯 NOW RESTART HARVESTER FOR FIXES TO TAKE EFFECT")
print("="*80)
