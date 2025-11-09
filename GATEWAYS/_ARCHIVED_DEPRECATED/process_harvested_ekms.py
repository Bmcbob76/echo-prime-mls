"""
HARVEST POST-PROCESSOR
Convert raw harvester outputs to proper EKM format with YAML frontmatter
"""
import sys
sys.path.insert(0, r'P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS')

from pathlib import Path
from ekm_generator import EKMGenerator

def process_harvested_ekms():
    """Process raw harvest files through EKM generator"""
    
    gen = EKMGenerator()
    output_dir = Path('P:/ECHO_PRIME/MLS_CLEAN/ekm_output')
    
    # Get recent harvested files (last 10)
    harvest_files = sorted(output_dir.glob('ekm_*.md'))[-10:]
    
    print(f"HARVEST POST-PROCESSOR")
    print(f"Processing {len(harvest_files)} raw harvest files...")
    print("=" * 60)
    
    processed = 0
    failed = 0
    
    for harvest_file in harvest_files:
        print(f"\n{harvest_file.name}")
        
        try:
            # Read raw harvest content
            raw_content = harvest_file.read_text()
            
            # Extract topic from filename
            topic = harvest_file.stem.replace('ekm_', '').replace('_', ' ')
            
            # Process raw harvest through generator
            result = gen.process_raw_harvest(str(harvest_file))
            
            if result:
                print(f"  OK Processed successfully")
                processed += 1
            else:
                print(f"  FAIL Processing failed")
                failed += 1
                
        except Exception as e:
            print(f"  ERROR: {e}")
            failed += 1
    
    print("\n" + "=" * 60)
    print(f"RESULTS:")
    print(f"  Processed: {processed}")
    print(f"  Failed: {failed}")
    print(f"  Total: {len(harvest_files)}")

if __name__ == "__main__":
    process_harvested_ekms()
