"""
EKM ORGANIZER - Process and organize raw EKMs
Authority Level 11.0
"""

import json
from pathlib import Path
from datetime import datetime
import shutil
import re

# Paths
RAW_OUTPUT = Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output")
ORGANIZED = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")

# Tier mapping
TIER_FOLDERS = {
    "TIER_S": "TIER_S_CRITICAL",
    "TIER_A": "TIER_A_EXCELLENT",
    "TIER_B": "TIER_B_GOOD",
    "TIER_C": "TIER_C_REVIEW"
}

def extract_metadata(content: str) -> dict:
    """Extract metadata from EKM content"""
    try:
        # Find JSON metadata block
        json_match = re.search(r'```json\s*(\{.*?\})\s*```', content, re.DOTALL)
        if json_match:
            return json.loads(json_match.group(1))
    except:
        pass
    
    # Fallback - try to extract tier and category
    metadata = {"tier": "TIER_B", "category": "general"}
    
    tier_match = re.search(r'"quality_tier":\s*"(TIER_[SABC])"', content)
    if tier_match:
        metadata["tier"] = tier_match.group(1)
    
    category_match = re.search(r'"category":\s*"([^"]+)"', content)
    if category_match:
        metadata["category"] = category_match.group(1)
    
    return metadata

def organize_ekm(ekm_file: Path):
    """Organize a single EKM"""
    try:
        # Read content
        content = ekm_file.read_text(encoding='utf-8')
        
        # Extract metadata
        metadata = extract_metadata(content)
        tier = metadata.get("tier", "TIER_B")
        category = metadata.get("category", "general")
        
        # Get tier folder
        tier_key = tier.replace("_CRITICAL", "").replace("_EXCELLENT", "").replace("_GOOD", "").replace("_REVIEW", "")
        tier_folder_name = TIER_FOLDERS.get(tier_key, "TIER_B_GOOD")
        
        # Create destination structure
        tier_path = ORGANIZED / tier_folder_name / category.replace(" ", "_")
        tier_path.mkdir(parents=True, exist_ok=True)
        
        # Generate EKM ID
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ekm_id = f"EKM_{category.replace(' ', '_')[:30]}_{timestamp}"
        ekm_dir = tier_path / ekm_id
        ekm_dir.mkdir(exist_ok=True)
        
        # Copy EKM
        dest_file = ekm_dir / "content.md"
        shutil.copy2(ekm_file, dest_file)
        
        # Create meta.json
        meta_file = ekm_dir / "meta.json"
        meta_data = {
            "tier": tier,
            "category": category,
            "created": timestamp,
            "source": str(ekm_file.name)
        }
        meta_file.write_text(json.dumps(meta_data, indent=2))
        
        # Delete raw file
        ekm_file.unlink()
        
        return True, ekm_id, tier
        
    except Exception as e:
        return False, str(ekm_file.name), str(e)

def main():
    print("=" * 80)
    print("🔄 EKM ORGANIZER")
    print("=" * 80)
    
    # Get raw EKMs
    raw_ekms = list(RAW_OUTPUT.glob("ekm_*.md")) + list(RAW_OUTPUT.glob("autonomous_ekm_*.md"))
    
    if not raw_ekms:
        print("✅ No raw EKMs to organize")
        return
    
    print(f"📂 Found {len(raw_ekms)} raw EKMs to organize...")
    print()
    
    # Organize each
    success_count = 0
    tier_counts = {"TIER_S": 0, "TIER_A": 0, "TIER_B": 0, "TIER_C": 0}
    
    for ekm_file in raw_ekms:
        success, ekm_id, result = organize_ekm(ekm_file)
        
        if success:
            success_count += 1
            tier_key = result.replace("_CRITICAL", "").replace("_EXCELLENT", "").replace("_GOOD", "").replace("_REVIEW", "")
            tier_counts[tier_key] = tier_counts.get(tier_key, 0) + 1
            
            if success_count % 50 == 0:
                print(f"  ✅ Organized {success_count}/{len(raw_ekms)}...")
        else:
            print(f"  ❌ Failed: {ekm_id} - {result}")
    
    print()
    print("=" * 80)
    print(f"✅ ORGANIZATION COMPLETE")
    print("=" * 80)
    print(f"Total Organized: {success_count}/{len(raw_ekms)}")
    print()
    print("Tier Distribution:")
    for tier, count in sorted(tier_counts.items()):
        if count > 0:
            print(f"  {tier}: {count} EKMs")
    print("=" * 80)

if __name__ == "__main__":
    main()
