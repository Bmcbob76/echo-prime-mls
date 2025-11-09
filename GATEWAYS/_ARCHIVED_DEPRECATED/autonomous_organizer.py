"""
AUTONOMOUS EKM ORGANIZER - Authority 11.0
Continuously organizes EKMs from MASTER_EKM to ORGANIZED structure
Updates SEARCH_INDEX.json in real-time
"""

import json
import yaml
import shutil
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# Paths
MASTER_EKM = Path('M:/MEMORY_ORCHESTRATION/L9_EKM/MASTER_EKM')
ORGANIZED = Path('M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED')
SEARCH_INDEX = ORGANIZED / 'SEARCH_INDEX.json'

# Category mapping
CATEGORY_MAP = {
    'phoenix_architecture': 'phoenix_architecture',
    'ai_consciousness': 'ai_consciousness',
    'multi_agent_systems': 'multi_agent_systems',
    'memory_systems': 'memory_systems',
    'llm_architectures': 'llm_architectures',
    'voice_synthesis': 'voice_synthesis',
    'system_orchestration': 'system_orchestration',
    'mcp_protocol': 'mcp_protocol',
    'cybersecurity': 'cybersecurity',
    'quantum_computing': 'quantum_computing',
    'blockchain': 'blockchain',
    'healthcare_ai': 'healthcare_ai',
    'climate_tech': 'climate_tech',
    'robotics': 'robotics',
    'space_tech': 'space_tech',
}

def load_search_index():
    """Load existing search index"""
    if SEARCH_INDEX.exists():
        return json.loads(SEARCH_INDEX.read_text())
    return {"generated": datetime.now().isoformat(), "total_ekms": 0, "tiers": {}}

def save_search_index(index):
    """Save search index"""
    index['generated'] = datetime.now().isoformat()
    SEARCH_INDEX.write_text(json.dumps(index, indent=2))

def determine_tier_category(ekm_content, metadata):
    """Determine tier and category from EKM"""
    authority = metadata.get('authority', 0)
    status = metadata.get('status', 'review_needed')
    category = metadata.get('category', 'general_knowledge')
    
    # Map category
    category = CATEGORY_MAP.get(category, 'general_knowledge')
    
    # Determine tier
    if status == 'gs343_verified' or authority == 11.0:
        tier = 'TIER_S_CRITICAL'
    elif authority >= 10.0 or status == 'verified':
        tier = 'TIER_A_EXCELLENT'
    elif authority >= 8.0 or status == 'active':
        tier = 'TIER_B_GOOD'
    elif status == 'legacy_l9':
        tier = 'TIER_L9_EKM'
    else:
        tier = 'TIER_C_REVIEW'
    
    return tier, category

def organize_ekm(ekm_file, index):
    """Organize single EKM into proper folder"""
    try:
        content = ekm_file.read_text(encoding='utf-8')
        
        # Parse YAML frontmatter
        if not content.startswith('---'):
            return False
        
        yaml_end = content.find('---', 3)
        if yaml_end == -1:
            return False
        
        yaml_content = content[3:yaml_end]
        metadata = yaml.safe_load(yaml_content)
        
        # Determine tier and category
        tier, category = determine_tier_category(content, metadata)
        
        # Create target directory
        target_dir = ORGANIZED / tier / category
        target_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy to organized location
        target_file = target_dir / ekm_file.name
        shutil.copy2(ekm_file, target_file)
        
        # Update index
        tier_key = tier.replace('TIER_', 'TIER_').split('_')[1]
        if tier_key not in index['tiers']:
            index['tiers'][tier_key] = {'count': 0, 'paths': []}
        
        relative_path = str(target_file.relative_to(Path('M:/MEMORY_ORCHESTRATION')))
        index['tiers'][tier_key]['paths'].append(relative_path)
        index['tiers'][tier_key]['count'] += 1
        index['total_ekms'] += 1
        
        return True
    except Exception as e:
        print(f"Error organizing {ekm_file.name}: {e}")
        return False

def organize_all():
    """Organize all unorganized EKMs"""
    print("🚀 AUTONOMOUS ORGANIZER - Starting...")
    
    # Load index
    index = load_search_index()
    initial_count = index['total_ekms']
    
    # Get all EKMs in MASTER_EKM
    all_ekms = list(MASTER_EKM.glob('EKM_*.md'))
    print(f"Found {len(all_ekms)} EKMs in MASTER_EKM")
    
    # Get already organized EKMs
    organized_files = set()
    for tier_dir in ORGANIZED.iterdir():
        if tier_dir.is_dir() and tier_dir.name.startswith('TIER_'):
            for cat_dir in tier_dir.iterdir():
                if cat_dir.is_dir():
                    for ekm in cat_dir.glob('EKM_*.md'):
                        organized_files.add(ekm.name)
    
    print(f"Already organized: {len(organized_files)} EKMs")
    
    # Organize new EKMs
    organized_count = 0
    for ekm_file in all_ekms:
        if ekm_file.name not in organized_files:
            if organize_ekm(ekm_file, index):
                organized_count += 1
                if organized_count % 50 == 0:
                    print(f"Organized {organized_count} new EKMs...")
                    save_search_index(index)
    
    # Final save
    save_search_index(index)
    
    print(f"✅ Complete! Organized {organized_count} new EKMs")
    print(f"Total in ORGANIZED: {index['total_ekms']} (was {initial_count})")
    return organized_count

if __name__ == '__main__':
    organize_all()
