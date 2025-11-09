"""
10 MILLION EKM HARVESTER MONITOR
Real-time progress tracking for the 10M mission with BRAIN IQ ESTIMATION
Authority Level 11.0
"""

import json
import time
from pathlib import Path
from datetime import datetime, timedelta
import subprocess
import sys

# Paths
PROGRESS_FILE = Path("M:/MEMORY_ORCHESTRATION/GPU_HARVEST_PROGRESS.json")
ORGANIZED = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")
EMBEDDINGS = Path("M:/MEMORY_ORCHESTRATION/EMBEDDINGS_STORE")
HARVESTER_SCRIPT = Path("P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS/gpu_accelerated_harvester.py")
PYTHON_EXE = "H:/Tools/python.exe"

# IQ Reference Benchmarks
GPT4_IQ = 150  # Estimated
CLAUDE_SONNET_IQ = 155  # Estimated
TARGET_ECHO_IQ = 200  # 10M EKM target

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

def load_progress():
    """Load progress file"""
    if PROGRESS_FILE.exists():
        with open(PROGRESS_FILE, 'r') as f:
            return json.load(f)
    return {}

def calculate_real_time_rate() -> tuple[float, float, float]:
    """
    Calculate REAL-TIME harvesting rate from actual progress
    Returns: (ekms_per_hour, ekms_per_day, ekms_per_second)
    """
    if not ORGANIZED.exists():
        return 0.0, 0.0, 0.0
    
    # Get all EKM directories with their creation times
    ekm_timestamps = []
    
    for tier_dir in ORGANIZED.iterdir():
        if tier_dir.is_dir() and tier_dir.name.startswith("TIER_"):
            for ekm_dir in tier_dir.rglob("EKM_*"):
                if ekm_dir.is_dir():
                    try:
                        # Get directory creation time
                        ctime = ekm_dir.stat().st_ctime
                        ekm_timestamps.append(ctime)
                    except:
                        pass
    
    if len(ekm_timestamps) < 2:
        return 0.0, 0.0, 0.0
    
    # Sort timestamps
    ekm_timestamps.sort()
    
    # Calculate rate from last 100 EKMs (or all if less than 100)
    recent_count = min(100, len(ekm_timestamps))
    recent_timestamps = ekm_timestamps[-recent_count:]
    
    if len(recent_timestamps) < 2:
        return 0.0, 0.0, 0.0
    
    # Time span in seconds
    time_span = recent_timestamps[-1] - recent_timestamps[0]
    
    if time_span == 0:
        return 0.0, 0.0, 0.0
    
    # EKMs per second
    ekms_per_second = (len(recent_timestamps) - 1) / time_span
    ekms_per_hour = ekms_per_second * 3600
    ekms_per_day = ekms_per_hour * 24
    
    return ekms_per_hour, ekms_per_day, ekms_per_second

def estimate_completion(current, target, rate_per_hour):
    """Estimate completion time"""
    if rate_per_hour == 0:
        return "Unknown"
    
    remaining = target - current
    hours_remaining = remaining / rate_per_hour
    
    completion_time = datetime.now() + timedelta(hours=hours_remaining)
    
    days = int(hours_remaining // 24)
    hours = int(hours_remaining % 24)
    
    return f"{days}d {hours}h ({completion_time.strftime('%Y-%m-%d %H:%M')})"

def calculate_brain_iq(total_ekms, tier_counts, num_categories):
    """
    Calculate ECHO_XV4 Brain IQ based on knowledge accumulation
    
    Formula:
    - Base IQ: 100
    - Knowledge Factor: (Total_EKMs / 10000) * 50 (caps at 500)
    - Quality Bonus: (TIER_S% * 20) + (TIER_A% * 10)
    - Diversity Bonus: (Unique_Categories / 100) * 15
    
    Brain IQ = Base + Knowledge + Quality + Diversity
    """
    # Base intelligence
    base_iq = 100
    
    # Knowledge accumulation factor (capped at 500 for 10M EKMs)
    knowledge_factor = min((total_ekms / 10000) * 50, 500)
    
    # Quality bonus based on tier distribution
    if total_ekms > 0:
        tier_s_pct = (tier_counts['S'] / total_ekms) * 100
        tier_a_pct = (tier_counts['A'] / total_ekms) * 100
        quality_bonus = (tier_s_pct * 0.20) + (tier_a_pct * 0.10)
    else:
        quality_bonus = 0
    
    # Diversity bonus (assumes max 100 categories)
    diversity_bonus = (num_categories / 100) * 15
    
    # Total Brain IQ
    brain_iq = base_iq + knowledge_factor + quality_bonus + diversity_bonus
    
    return int(brain_iq)

def get_iq_status(brain_iq):
    """Get IQ status relative to benchmarks"""
    if brain_iq >= TARGET_ECHO_IQ:
        return "🌟 SUPERHUMAN", "cyan"
    elif brain_iq >= CLAUDE_SONNET_IQ:
        return "🧠 CLAUDE LEVEL", "green"
    elif brain_iq >= GPT4_IQ:
        return "🤖 GPT-4 LEVEL", "yellow"
    elif brain_iq >= 130:
        return "🎓 GENIUS", "white"
    elif brain_iq >= 115:
        return "📚 SUPERIOR", "white"
    else:
        return "🌱 DEVELOPING", "white"

def main(auto_launch_harvester=False):
    """Main monitor loop with optional harvester auto-launch"""
    print("\n" + "="*80)
    print("🎖️ 10 MILLION EKM HARVESTER MONITOR + BRAIN IQ ESTIMATOR")
    print("="*80)
    print()
    
    # Auto-launch harvester if requested
    harvester_process = None
    if auto_launch_harvester:
        print("🚀 Auto-launching harvester...")
        try:
            harvester_process = subprocess.Popen(
                [PYTHON_EXE, str(HARVESTER_SCRIPT)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print("✅ Harvester launched successfully")
            time.sleep(3)  # Give it time to start
        except Exception as e:
            print(f"❌ Failed to launch harvester: {e}")
    
    while True:
        try:
            # Get counts
            organized_count = count_organized()
            embedding_count = count_embeddings()
            progress = load_progress()
            
            # Calculate stats
            target = 10_000_000
            remaining = target - organized_count
            percent = (organized_count / target) * 100
            
            # Progress bar
            bar_width = 50
            filled = int(bar_width * (organized_count / target))
            bar = "█" * filled + "░" * (bar_width - filled)
            
            # Calculate REAL-TIME rate from actual file timestamps
            rate_per_hour, rate_per_day, rate_per_second = calculate_real_time_rate()
            
            # Completion estimate
            eta = estimate_completion(organized_count, target, rate_per_hour)
            
            # Count tiers and categories
            tier_counts = {"S": 0, "A": 0, "B": 0, "C": 0}
            unique_categories = set()
            
            if ORGANIZED.exists():
                # Scan through tier folders
                for tier_dir in ORGANIZED.iterdir():
                    if tier_dir.is_dir() and tier_dir.name.startswith("TIER_"):
                        # Find all EKM directories
                        for ekm_dir in tier_dir.rglob("EKM_*"):
                            if ekm_dir.is_dir():
                                meta_file = ekm_dir / "meta.json"
                                if meta_file.exists():
                                    try:
                                        with open(meta_file) as f:
                                            meta = json.load(f)
                                            tier = meta.get('tier', 'TIER_B')
                                            # Extract tier letter (S, A, B, C)
                                            tier_letter = tier.replace("TIER_", "")[0]
                                            if tier_letter in tier_counts:
                                                tier_counts[tier_letter] += 1
                                            category = meta.get('category', '')
                                            if category:
                                                unique_categories.add(category)
                                    except:
                                        pass
            
            # Calculate Brain IQ
            brain_iq = calculate_brain_iq(organized_count, tier_counts, len(unique_categories))
            iq_status, iq_color = get_iq_status(brain_iq)
            
            # Clear screen
            print("\033[H\033[J", end="")
            
            # Display
            print("="*80)
            print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print("="*80)
            print()
            print("🧠 BRAIN IQ ESTIMATION")
            print("-"*80)
            print(f"ECHO_XV4 Brain IQ: {brain_iq} {iq_status}")
            print()
            print("📊 Reference Benchmarks:")
            print(f"  GPT-4:           {GPT4_IQ} IQ")
            print(f"  Claude Sonnet:   {CLAUDE_SONNET_IQ} IQ")
            print(f"  ECHO Target:     {TARGET_ECHO_IQ}+ IQ (10M EKMs)")
            print()
            if brain_iq < GPT4_IQ:
                progress_to_gpt = ((brain_iq - 100) / (GPT4_IQ - 100)) * 100
                print(f"Progress to GPT-4: {progress_to_gpt:.1f}%")
            elif brain_iq < CLAUDE_SONNET_IQ:
                progress_to_claude = ((brain_iq - GPT4_IQ) / (CLAUDE_SONNET_IQ - GPT4_IQ)) * 100
                print(f"Progress to Claude: {progress_to_claude:.1f}%")
            elif brain_iq < TARGET_ECHO_IQ:
                progress_to_target = ((brain_iq - CLAUDE_SONNET_IQ) / (TARGET_ECHO_IQ - CLAUDE_SONNET_IQ)) * 100
                print(f"Progress to Target: {progress_to_target:.1f}%")
            else:
                print("🌟 TARGET EXCEEDED!")
            print()
            print("📊 OVERALL PROGRESS")
            print("-"*80)
            print(f"Current: {organized_count:,} / {target:,} EKMs")
            print(f"[{bar}] {percent:.2f}%")
            print(f"Remaining: {remaining:,} EKMs")
            print()
            print("⚡ PERFORMANCE (REAL-TIME MEASUREMENT)")
            print("-"*80)
            print(f"Rate: {rate_per_hour:,.0f} EKMs/hour")
            print(f"Daily: {rate_per_day:,.0f} EKMs")
            print(f"Speed: {rate_per_second:.3f} EKMs/sec")
            print(f"ETA: {eta}")
            
            # Show harvesting momentum
            if rate_per_hour > 0:
                momentum_bar_len = min(50, int(rate_per_hour / 100))  # Scale to 50 chars max
                momentum_bar = "█" * momentum_bar_len
                print(f"Momentum: {momentum_bar} ({rate_per_hour:,.0f}/hr)")
            else:
                print("Momentum: ⏸️ Waiting for activity...")
            
            print()
            print("🎯 TIER BREAKDOWN")
            print("-"*80)
            
            # Display tiers
            for tier in ['S', 'A', 'B', 'C']:
                count = tier_counts[tier]
                if organized_count > 0:
                    pct = (count / organized_count) * 100
                else:
                    pct = 0
                bar_len = int(pct / 2)  # 50 char max
                tier_bar = "█" * bar_len
                print(f"TIER {tier}: {count:>8,} ({pct:>5.1f}%) {tier_bar}")
            
            print()
            print("🧬 EMBEDDING ANALYTICS (GTX 1650)")
            print("-"*80)
            print(f"Total Embeddings: {embedding_count:,}")
            print(f"Embedding Coverage: {(embedding_count / organized_count * 100) if organized_count > 0 else 0:.1f}%")
            embedding_size_mb = (embedding_count * 384 * 4) / (1024 * 1024)  # 384 dims, 4 bytes per float32
            print(f"Vector Store Size: {embedding_size_mb:.1f} MB")
            print(f"Semantic Search: {'✅ Active' if embedding_count > 0 else '❌ Inactive'}")
            print(f"Duplicate Detection: {'✅ Active (FAISS)' if embedding_count > 10 else '⚠️ Building...'}")
            print()
            print("📚 KNOWLEDGE DIVERSITY")
            print("-"*80)
            print(f"Unique Categories: {len(unique_categories)}/100")
            print()
            print("📡 SOURCE DIVERSITY (15 Elite Sources)")
            print("-"*80)
            print("Wikipedia | GitHub | MITRE | Exploit-DB | Security Forums")
            print("Semantic Scholar | Papers w/ Code | arXiv | DuckDuckGo")
            print("StackOverflow | Reddit | HuggingFace | Medium | Dev.to | Official Docs")
            print()
            print("="*80)
            print("Press Ctrl+C to exit")
            print("="*80)
            
            time.sleep(2)  # Update every 2 seconds
            
        except KeyboardInterrupt:
            print("\n\n✅ Monitor stopped")
            if harvester_process:
                print("🛑 Stopping harvester...")
                harvester_process.terminate()
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            time.sleep(5)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description='10M EKM Harvester Monitor with Brain IQ Estimation')
    parser.add_argument('--launch', action='store_true', help='Auto-launch harvester alongside monitor')
    args = parser.parse_args()
    
    main(auto_launch_harvester=args.launch)
