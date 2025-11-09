"""
HARVEST MONITOR - Real-time progress tracking for 100K mission
Authority Level 11.0

Run this in a separate terminal while harvesting to see live progress.
Enhanced analytics for 100K EKM harvest.
"""

import time
import json
from pathlib import Path
from datetime import datetime, timedelta
import os

# Paths
ORGANIZED_BASE = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")
RAW_OUTPUT = Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output")
TRACKER_FILE = Path("M:/MEMORY_ORCHESTRATION/HARVEST_TRACKER.json")
INPUT_FILE = Path("M:/MEMORY_ORCHESTRATION/HARVEST_INPUT.txt")
PROGRESS_FILE = Path("M:/MEMORY_ORCHESTRATION/GPU_HARVEST_PROGRESS.json")

# Config - 100K MISSION
TARGET = 100000
REFRESH_SECONDS = 5
START_TIME = None
LAST_COUNT = 0
LAST_CHECK_TIME = None

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def count_ekms_by_tier():
    """Count EKMs in each tier"""
    counts = {}
    total = 0
    
    for tier in ["TIER_S_CRITICAL", "TIER_A_EXCELLENT", "TIER_B_GOOD", "TIER_C_REVIEW"]:
        tier_path = ORGANIZED_BASE / tier
        if tier_path.exists():
            count = len(list(tier_path.rglob("EKM_*.md")))
            counts[tier] = count
            total += count
        else:
            counts[tier] = 0
    
    return counts, total

def count_raw_ekms():
    """Count raw unprocessed EKMs"""
    if RAW_OUTPUT.exists():
        return len(list(RAW_OUTPUT.glob("ekm_*.md")))
    return 0

def count_sources_by_type():
    """Count EKMs by source type from tier directories"""
    sources = {}
    
    for tier in ["TIER_S_CRITICAL", "TIER_A_EXCELLENT", "TIER_B_GOOD", "TIER_C_REVIEW"]:
        tier_path = ORGANIZED_BASE / tier
        if tier_path.exists():
            for ekm_file in tier_path.rglob("EKM_*.md"):
                try:
                    content = ekm_file.read_text(encoding='utf-8')
                    # Extract source types from content
                    if 'Wikipedia' in content:
                        sources['Wikipedia'] = sources.get('Wikipedia', 0) + 1
                    if 'StackOverflow' in content:
                        sources['StackOverflow'] = sources.get('StackOverflow', 0) + 1
                    if 'Reddit' in content:
                        sources['Reddit'] = sources.get('Reddit', 0) + 1
                    if 'HuggingFace' in content:
                        sources['HuggingFace'] = sources.get('HuggingFace', 0) + 1
                    if 'arXiv' in content:
                        sources['arXiv'] = sources.get('arXiv', 0) + 1
                    if 'GitHub' in content:
                        sources['GitHub'] = sources.get('GitHub', 0) + 1
                    if 'Medium' in content or 'Dev.to' in content:
                        sources['Medium/Dev.to'] = sources.get('Medium/Dev.to', 0) + 1
                    if 'Semantic Scholar' in content:
                        sources['Semantic Scholar'] = sources.get('Semantic Scholar', 0) + 1
                except:
                    pass
    
    return sources

def count_by_category(tier):
    """Count top categories in a tier"""
    tier_path = ORGANIZED_BASE / tier
    if not tier_path.exists():
        return []
    
    categories = {}
    for category_dir in tier_path.iterdir():
        if category_dir.is_dir():
            count = len(list(category_dir.glob("EKM_*.md")))
            if count > 0:
                categories[category_dir.name] = count
    
    # Return top 5
    sorted_cats = sorted(categories.items(), key=lambda x: x[1], reverse=True)
    return sorted_cats[:5]

def load_tracker():
    """Load harvest tracker"""
    if TRACKER_FILE.exists():
        with open(TRACKER_FILE, 'r') as f:
            return json.load(f)
    return {"completed": [], "failed": []}

def count_topics():
    """Count total topics"""
    if not INPUT_FILE.exists():
        return 0
    with open(INPUT_FILE, 'r') as f:
        return len([l for l in f if l.strip()])

def format_bar(current, target, width=50):
    """Create progress bar"""
    if target == 0:
        return "[" + " " * width + "] 0%"
    
    percentage = min(100, (current / target) * 100)
    filled = int((current / target) * width)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {percentage:.1f}%"

def display_dashboard():
    """Display live monitoring dashboard with enhanced 100K analytics"""
    global START_TIME, LAST_COUNT, LAST_CHECK_TIME
    
    clear_screen()
    
    # Header
    print("=" * 80)
    print("🎖️ 100K HARVEST MONITOR - AUTHORITY 11.0")
    print("=" * 80)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Count EKMs
    tier_counts, total = count_ekms_by_tier()
    raw_count = count_raw_ekms()
    
    # Initialize timing
    if START_TIME is None:
        START_TIME = datetime.now()
        LAST_COUNT = total
        LAST_CHECK_TIME = datetime.now()
    
    # Calculate rates
    elapsed_total = (datetime.now() - START_TIME).total_seconds()
    elapsed_recent = (datetime.now() - LAST_CHECK_TIME).total_seconds()
    
    if elapsed_total > 0:
        overall_rate = total / (elapsed_total / 3600)  # EKMs per hour
    else:
        overall_rate = 0
    
    if elapsed_recent >= REFRESH_SECONDS and LAST_COUNT != total:
        recent_rate = (total - LAST_COUNT) / (elapsed_recent / 3600)
        LAST_COUNT = total
        LAST_CHECK_TIME = datetime.now()
    else:
        recent_rate = overall_rate
    
    # Calculate ETA
    remaining = TARGET - total
    if recent_rate > 0:
        hours_remaining = remaining / recent_rate
        eta = datetime.now() + timedelta(hours=hours_remaining)
        eta_str = eta.strftime('%Y-%m-%d %H:%M')
    else:
        eta_str = "Calculating..."
        hours_remaining = 0
    
    # Overall progress
    print("📊 OVERALL PROGRESS")
    print("-" * 80)
    print(f"Current: {total:,} / {TARGET:,} EKMs")
    print(format_bar(total, TARGET))
    print(f"Remaining: {remaining:,} EKMs ({(remaining/TARGET)*100:.1f}%)")
    print(f"Raw Queue: {raw_count:,} pending organization")
    print()
    
    # Performance metrics
    print("⚡ PERFORMANCE METRICS")
    print("-" * 80)
    print(f"Overall Rate:  {overall_rate:,.0f} EKMs/hour")
    print(f"Recent Rate:   {recent_rate:,.0f} EKMs/hour")
    print(f"Runtime:       {elapsed_total/3600:.1f} hours")
    if hours_remaining > 0:
        print(f"ETA:           {eta_str} ({hours_remaining:.1f} hours remaining)")
    print()
    
    # Tier breakdown with percentages
    print("🎯 TIER BREAKDOWN")
    print("-" * 80)
    tier_s = tier_counts.get("TIER_S_CRITICAL", 0)
    tier_a = tier_counts.get("TIER_A_EXCELLENT", 0)
    tier_b = tier_counts.get("TIER_B_GOOD", 0)
    tier_c = tier_counts.get("TIER_C_REVIEW", 0)
    
    quality_score = ((tier_s + tier_a) / total * 100) if total > 0 else 0
    
    print(f"TIER S (95-100):  {tier_s:6,} ({tier_s/total*100 if total>0 else 0:5.1f}%)  {format_bar(tier_s, total//4, 25)}")
    print(f"TIER A (85-94):   {tier_a:6,} ({tier_a/total*100 if total>0 else 0:5.1f}%)  {format_bar(tier_a, total//4, 25)}")
    print(f"TIER B (70-84):   {tier_b:6,} ({tier_b/total*100 if total>0 else 0:5.1f}%)  {format_bar(tier_b, total//4, 25)}")
    print(f"TIER C (<70):     {tier_c:6,} ({tier_c/total*100 if total>0 else 0:5.1f}%)  {format_bar(tier_c, total//4, 25)}")
    print(f"\n🏆 Quality Score: {quality_score:.1f}% (S+A combined) - Target: 50%+")
    print()
    
    # Top categories
    print("🔥 TOP CATEGORIES (TIER_A_EXCELLENT)")
    print("-" * 80)
    top_cats = count_by_category("TIER_A_EXCELLENT")
    if top_cats:
        for cat, count in top_cats[:10]:  # Show top 10
            print(f"  {cat[:35]:35} {count:5,} EKMs")
    else:
        print("  No EKMs yet...")
    print()
    
    # Source diversity (sample every 10 iterations to save time)
    if int(elapsed_total) % 50 < 10:  # Sample during first 10 seconds of each minute
        sources = count_sources_by_type()
        if sources:
            print("📡 SOURCE DIVERSITY (Top 8)")
            print("-" * 80)
            sorted_sources = sorted(sources.items(), key=lambda x: x[1], reverse=True)
            for source, count in sorted_sources[:8]:
                print(f"  {source[:25]:25} {count:5,} EKMs ({count/total*100 if total>0 else 0:4.1f}%)")
            print()
    
    # Milestone tracking
    milestones = [10000, 25000, 50000, 75000, 100000]
    next_milestone = next((m for m in milestones if m > total), None)
    if next_milestone:
        milestone_remaining = next_milestone - total
        if recent_rate > 0:
            milestone_hours = milestone_remaining / recent_rate
            print(f"🎯 NEXT MILESTONE: {next_milestone:,} EKMs")
            print(f"   ({milestone_remaining:,} remaining, ~{milestone_hours:.1f} hours)")
        print()
    
    print("=" * 80)
    print(f"↻ Refreshing every {REFRESH_SECONDS} seconds... (Ctrl+C to stop)")
    print(f"🎖️ AUTHORITY 11.0 - 100 SUBJECTS - 15 SOURCES")
    print("=" * 80)

def main():
    """Main monitoring loop"""
    print("Starting harvest monitor...")
    print("Waiting 3 seconds for initial data...")
    time.sleep(3)
    
    try:
        while True:
            display_dashboard()
            time.sleep(REFRESH_SECONDS)
    except KeyboardInterrupt:
        print("\n\n🛑 Monitor stopped by user")
        tier_counts, total = count_ekms_by_tier()
        print(f"\nFinal count: {total:,} EKMs")

if __name__ == "__main__":
    main()
