"""
GPU 2 - LARGE BATCH MIGRATION PROCESSOR
Processes 100 modules at a time for maximum throughput
"""
import sys
sys.path.insert(0, r'P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS')

from legacy_to_new_format import LegacyEKMMigrator
from pathlib import Path
import json

def migrate_large_batch(start_idx=0, batch_size=100):
    migrator = LegacyEKMMigrator()
    
    # Get all legacy modules
    all_modules = sorted([d for d in migrator.legacy_dir.iterdir() if d.is_dir()])
    batch_modules = all_modules[start_idx:start_idx + batch_size]
    
    print(f"GPU 2 LARGE BATCH MIGRATION")
    print(f"Processing modules {start_idx} to {start_idx + len(batch_modules)}")
    print(f"Batch size: {len(batch_modules)}")
    print(f"Total modules: {len(all_modules)}")
    print("=" * 60)
    
    results = {
        "migrated": 0,
        "failed": 0,
        "skipped": 0,
        "voice_bindings": 0,
        "embeddings": 0
    }
    
    for i, module in enumerate(batch_modules, 1):
        if i % 10 == 0:
            print(f"[{i}/{len(batch_modules)}] Progress: {results['migrated']} migrated, {results['skipped']} skipped")
        
        ekm_data = migrator.convert_module(module)
        if ekm_data:
            migrator.write_ekm_file(ekm_data)
            results["migrated"] += 1
            
            yaml_data = ekm_data["yaml_data"]
            
            if yaml_data.get("voice_bind"):
                results["voice_bindings"] += 1
            if yaml_data.get("embedding_path"):
                results["embeddings"] += 1
        else:
            results["skipped"] += 1
    
    print("\n" + "=" * 60)
    print(f"LARGE BATCH COMPLETE:")
    print(f"  Migrated: {results['migrated']}")
    print(f"  Skipped: {results['skipped']}")
    print(f"  Voice Bindings: {results['voice_bindings']}")
    print(f"  Embeddings: {results['embeddings']}")
    
    return results

if __name__ == "__main__":
    batch_num = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    start = batch_num * 100
    migrate_large_batch(start, 100)
