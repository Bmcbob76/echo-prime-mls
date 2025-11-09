"""
REBUILD SEARCH INDEX - Scan all organized EKMs and rebuild index
"""

import json
import yaml
from pathlib import Path
from datetime import datetime

ORGANIZED = Path('M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED')
SEARCH_INDEX = ORGANIZED / 'SEARCH_INDEX.json'

def rebuild_index():
    """Rebuild search index from all organized EKMs"""
    print("🔄 REBUILDING SEARCH INDEX...")
    
    index = {
        "generated": datetime.now().isoformat(),
        "total_ekms": 0,
        "tiers": {}
    }
    
    # Scan all tier directories
    for tier_dir in ORGANIZED.iterdir():
        if not tier_dir.is_dir() or not tier_dir.name.startswith('TIER_'):
            continue
        
        tier_key = tier_dir.name.replace('TIER_', '').replace('_CRITICAL', '').replace('_EXCELLENT', '').replace('_GOOD', '').replace('_REVIEW', '').replace('_EKM', '')
        if tier_key not in index['tiers']:
            index['tiers'][tier_key] = {'count': 0, 'paths': []}
        
        # Scan all category directories
        for cat_dir in tier_dir.iterdir():
            if not cat_dir.is_dir():
                continue
            
            # Scan all EKMs
            for ekm_file in cat_dir.glob('EKM_*.md'):
                relative_path = str(ekm_file.relative_to(Path('M:/MEMORY_ORCHESTRATION')))
                index['tiers'][tier_key]['paths'].append(relative_path)
                index['tiers'][tier_key]['count'] += 1
                index['total_ekms'] += 1
    
    # Save index
    SEARCH_INDEX.write_text(json.dumps(index, indent=2))
    
    print(f"✅ Index rebuilt: {index['total_ekms']} EKMs indexed")
    for tier, data in sorted(index['tiers'].items()):
        print(f"  {tier}: {data['count']} EKMs")
    
    return index

if __name__ == '__main__':
    rebuild_index()
