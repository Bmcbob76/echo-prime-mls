"""
GPU 2 - MIGRATION BATCH PROCESSOR
Processes 50 modules at a time for optimal GPU utilization
"""
import sys
sys.path.insert(0, r'P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS')

from legacy_to_new_format import LegacyEKMMigrator
from pathlib import Path
import json

def migrate_batch(start_idx=0, batch_size=50):
    migrator = LegacyEKMMigrator()
    
    # Get all legacy modules
    all_modules = sorted([d for d in migrator.legacy_dir.iterdir() if d.is_dir()])
    batch_modules = all_modules[start_idx:start_idx + batch_size]
    
    print(f"GPU 2 MIGRATION BATCH")
    print(f"Processing modules {start_idx} to {start_idx + len(batch_modules)}")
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
        print(f"[{i}/{len(batch_modules)}] {module.name}...", end=" ")
        
        ekm_data = migrator.convert_module(module)
        if ekm_data:
            migrator.write_ekm_file(ekm_data)
            results["migrated"] += 1
            
            ekm_id = ekm_data["ekm_id"]
            yaml_data = ekm_data["yaml_data"]
            
            if yaml_data.get("voice_bind"):
                results["voice_bindings"] += 1
            if yaml_data.get("embedding_path"):
                results["embeddings"] += 1
            
            print(f"OK {ekm_id}")
        else:
            results["skipped"] += 1
            print("SKIP")
    
    print("\n" + "=" * 60)
    print(f"BATCH COMPLETE:")
    print(f"  Migrated: {results['migrated']}")
    print(f"  Skipped: {results['skipped']}")
    print(f"  Voice Bindings: {results['voice_bindings']}")
    print(f"  Embeddings: {results['embeddings']}")
    
    return results

if __name__ == "__main__":
    batch_num = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    start = batch_num * 50
    migrate_batch(start, 50)
