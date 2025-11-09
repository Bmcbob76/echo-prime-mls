"""
MIGRATE MASTER_EKM TO ORGANIZED
Process legacy EKMs and move to tier structure
Authority Level 11.0
"""

import re
import json
from pathlib import Path
from datetime import datetime
import shutil

SOURCE = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/MASTER_EKM")
ORGANIZED_BASE = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")

# Import scoring functions from organizer
import sys
sys.path.append('P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS')

# Load the organizer module
with open('P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS/process_and_organize_ekms.py') as f:
    exec(f.read(), globals())

print("=" * 80)
print("MIGRATING MASTER_EKM TO ORGANIZED STRUCTURE")
print("=" * 80)

# Get all EKMs
ekms = list(SOURCE.glob("*.md"))
print(f"Found {len(ekms)} EKMs in MASTER_EKM\n")

success = 0
failed = 0

for i, ekm_file in enumerate(ekms, 1):
    if i % 100 == 0:
        print(f"\n[{i}/{len(ekms)}] Progress checkpoint...")
    
    try:
        # Read content
        content = ekm_file.read_text(encoding='utf-8', errors='ignore')
        
        # Score it
        score_val = score_ekm(content)
        
        # Detect category
        category = detect_category(content)
        
        # Determine tier
        if score_val >= 95:
            tier = "TIER_S_CRITICAL"
        elif score_val >= 85:
            tier = "TIER_A_EXCELLENT"
        elif score_val >= 70:
            tier = "TIER_B_GOOD"
        else:
            tier = "TIER_C_REVIEW"
        
        # Create destination
        dest_dir = ORGANIZED_BASE / tier / category
        dest_dir.mkdir(parents=True, exist_ok=True)
        
        # Move file
        dest_file = dest_dir / ekm_file.name
        shutil.move(str(ekm_file), str(dest_file))
        
        if i % 50 == 0:
            print(f"  [{i}] {tier} / {category} (score: {score_val})")
        
        success += 1
        
    except Exception as e:
        print(f"  [{i}] ❌ {ekm_file.name[:40]}: {e}")
        failed += 1

print("\n" + "=" * 80)
print("MIGRATION COMPLETE")
print("=" * 80)
print(f"Success: {success}")
print(f"Failed:  {failed}")
print(f"\nMASTER_EKM remaining: {len(list(SOURCE.glob('*.md')))}")

# Show tier breakdown
print("\nBY TIER:")
for tier in ["TIER_S_CRITICAL", "TIER_A_EXCELLENT", "TIER_B_GOOD", "TIER_C_REVIEW"]:
    tier_path = ORGANIZED_BASE / tier
    if tier_path.exists():
        count = len(list(tier_path.rglob("*.md")))
        print(f"  {tier}: {count} EKMs")
