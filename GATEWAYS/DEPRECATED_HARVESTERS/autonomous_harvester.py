"""
AUTONOMOUS HARVESTER - Complete harvesting system
Authority Level 11.0

This script coordinates:
1. Topic generation
2. Continuous harvesting via MCP
3. Quality scoring and organization
4. Progress tracking
"""

import json
import time
from pathlib import Path
import subprocess
import sys

# Paths
INPUT_FILE = Path("M:/MEMORY_ORCHESTRATION/HARVEST_INPUT.txt")
TRACKER_FILE = Path("M:/MEMORY_ORCHESTRATION/HARVEST_TRACKER.json")
ORGANIZED_BASE = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")

# Configuration
BATCH_SIZE = 20  # Topics per batch
TARGET_COUNT = 10000  # Target EKM count

def run_setup():
    """Setup directory structure"""
    print("🔧 Setting up structure...")
    subprocess.run([
        r"H:\Tools\python.exe",
        r"P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\setup_organized_structure.py"
    ])

def generate_topics():
    """Generate comprehensive topic list"""
    print("📝 Generating topics...")
    subprocess.run([
        r"H:\Tools\python.exe",
        r"P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS\comprehensive_topic_generator.py"
    ])

def count_current_ekms():
    """Count all organized EKMs"""
    total = 0
    for tier_dir in ORGANIZED_BASE.glob("TIER_*"):
        total += len(list(tier_dir.rglob("EKM_*.md")))
    return total

def load_tracker():
    """Load progress tracker"""
    if TRACKER_FILE.exists():
        with open(TRACKER_FILE, 'r') as f:
            return json.load(f)
    return {"completed": [], "failed": [], "current_count": 0}

def save_tracker(tracker):
    """Save progress"""
    with open(TRACKER_FILE, 'w') as f:
        json.dump(tracker, f, indent=2)

def get_next_topics(batch_size):
    """Get next batch of topics to process"""
    if not INPUT_FILE.exists():
        return []
    
    tracker = load_tracker()
    completed = set(tracker.get("completed", []))
    
    with open(INPUT_FILE, 'r') as f:
        all_topics = [line.strip() for line in f if line.strip()]
    
    pending = [t for t in all_topics if t not in completed]
    return pending[:batch_size]

def main():
    """Main autonomous harvesting loop"""
    print("=" * 70)
    print("AUTONOMOUS HARVESTER - Authority Level 11.0")
    print("=" * 70)
    
    # Initial setup
    if not ORGANIZED_BASE.exists():
        print("\n🔧 First run - setting up structure...")
        run_setup()
    
    if not INPUT_FILE.exists():
        print("\n📝 Generating topic queue...")
        generate_topics()
    
    # Main harvesting loop
    tracker = load_tracker()
    iteration = 0
    
    while True:
        iteration += 1
        current_count = count_current_ekms()
        
        print(f"\n{'='*70}")
        print(f"ITERATION {iteration}")
        print(f"Current EKMs: {current_count}/{TARGET_COUNT}")
        print(f"Completed topics: {len(tracker.get('completed', []))}")
        print(f"{'='*70}")
        
        if current_count >= TARGET_COUNT:
            print(f"\n🎯 TARGET REACHED: {current_count} EKMs!")
            break
        
        # Get next batch
        topics = get_next_topics(BATCH_SIZE)
        
        if not topics:
            print("\n⚠️ No more topics in queue!")
            print("   Current count:", current_count)
            if current_count < TARGET_COUNT:
                print(f"   Still need {TARGET_COUNT - current_count} more EKMs")
                print("   Regenerating topics...")
                generate_topics()
                continue
            break
        
        print(f"\n📋 Next batch: {len(topics)} topics")
        for i, topic in enumerate(topics[:5], 1):
            print(f"   {i}. {topic}")
        if len(topics) > 5:
            print(f"   ... and {len(topics) - 5} more")
        
        print(f"\n⚠️ READY FOR CLAUDE MCP HARVESTING")
        print(f"   Claude should now call harv_harvest_topic for each topic")
        print(f"   Then run quality scorer and organizer")
        
        # In autonomous mode, Claude will:
        # 1. Call harv_harvest_topic(topic, depth=3, generate_ekm=true) for each
        # 2. Process harvests
        # 3. Score and organize
        # 4. Update tracker
        
        # Simulated progress for now
        print(f"\n⏸️ Waiting for Claude to process batch...")
        print(f"   Set tracker['completed'] when done")
        
        # Exit for manual Claude processing
        break
    
    print(f"\n✅ BATCH READY FOR PROCESSING")
    print(f"   Topics file: {INPUT_FILE}")
    print(f"   Tracker: {TRACKER_FILE}")

if __name__ == "__main__":
    main()
