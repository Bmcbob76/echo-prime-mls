"""Quick test of monitor count functions"""
from pathlib import Path

ORGANIZED = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")
EMBEDDINGS = Path("M:/MEMORY_ORCHESTRATION/EMBEDDINGS_STORE")

def count_organized():
    """Count organized EKMs"""
    if not ORGANIZED.exists():
        return 0
    
    # Count all EKM_* directories recursively
    count = 0
    for tier_dir in ORGANIZED.iterdir():
        if tier_dir.is_dir() and tier_dir.name.startswith("TIER_"):
            for item in tier_dir.rglob("EKM_*"):
                if item.is_dir():  # Only count directories
                    count += 1
    return count

def count_embeddings():
    """Count generated embeddings"""
    if not EMBEDDINGS.exists():
        return 0
    return len(list(EMBEDDINGS.glob("*.npy")))

print("Testing counts...")
print(f"Organized EKMs: {count_organized():,}")
print(f"Embeddings: {count_embeddings():,}")
