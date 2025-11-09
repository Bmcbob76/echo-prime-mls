"""
100K HARVEST MONITOR - Enhanced Analytics
Authority Level 11.0
"""
import time, json, os
from pathlib import Path
from datetime import datetime, timedelta

ORGANIZED = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")
RAW = Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output")
TARGET = 100000
REFRESH = 5
START = None
LAST = 0
LAST_TIME = None

def clear(): os.system('cls' if os.name == 'nt' else 'clear')

def count_tiers():
    counts, total = {}, 0
    for t in ["TIER_S_CRITICAL", "TIER_A_EXCELLENT", "TIER_B_GOOD", "TIER_C_REVIEW"]:
        p = ORGANIZED / t
        c = len(list(p.rglob("EKM_*.md"))) if p.exists() else 0
        counts[t] = c
        total += c
    return counts, total

def count_raw(): return len(list(RAW.glob("ekm_*.md"))) if RAW.exists() else 0

def top_cats(tier):
    p = ORGANIZED / tier
    if not p.exists(): return []
    cats = {d.name: len(list(d.glob("EKM_*.md"))) for d in p.iterdir() if d.is_dir()}
    return sorted(cats.items(), key=lambda x: x[1], reverse=True)[:10]

def bar(cur, tgt, w=50):
    if tgt == 0: return "[" + " "*w + "] 0%"
    pct = min(100, (cur/tgt)*100)
    fill = int((cur/tgt)*w)
    return f"[{'█'*fill}{'░'*(w-fill)}] {pct:.1f}%"

def dashboard():
    global START, LAST, LAST_TIME
    clear()
    
    print("="*80)
    print("🎖️ 100K HARVEST MONITOR - AUTHORITY 11.0")
    print("="*80)
    print(f"⏰ {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    tiers, total = count_tiers()
    raw = count_raw()
    
    if START is None:
        START = datetime.now()
        LAST = total
        LAST_TIME = datetime.now()
    
    elapsed = (datetime.now() - START).total_seconds()
    recent_elapsed = (datetime.now() - LAST_TIME).total_seconds()
    
    overall_rate = total / (elapsed / 3600) if elapsed > 0 else 0
    
    if recent_elapsed >= REFRESH and LAST != total:
        recent_rate = (total - LAST) / (recent_elapsed / 3600)
        LAST = total
        LAST_TIME = datetime.now()
    else:
        recent_rate = overall_rate
    
    remaining = TARGET - total
    if recent_rate > 0:
        hrs_left = remaining / recent_rate
        eta = datetime.now() + timedelta(hours=hrs_left)
        eta_str = eta.strftime('%Y-%m-%d %H:%M')
    else:
        eta_str = "Calculating..."
        hrs_left = 0
    
    print("📊 OVERALL PROGRESS")
    print("-"*80)
    print(f"Current: {total:,} / {TARGET:,} EKMs")
    print(bar(total, TARGET))
    print(f"Remaining: {remaining:,} EKMs ({(remaining/TARGET)*100:.1f}%)")
    print(f"Raw Queue: {raw:,} pending\n")
    
    print("⚡ PERFORMANCE")
    print("-"*80)
    print(f"Overall:  {overall_rate:,.0f} EKMs/hr")
    print(f"Recent:   {recent_rate:,.0f} EKMs/hr  ⚡")
    print(f"Runtime:  {elapsed/3600:.1f} hrs")
    if hrs_left > 0: print(f"ETA:      {eta_str} ({hrs_left:.1f} hrs)\n")
    else: print()
    
    s = tiers.get("TIER_S_CRITICAL", 0)
    a = tiers.get("TIER_A_EXCELLENT", 0)
    b = tiers.get("TIER_B_GOOD", 0)
    c = tiers.get("TIER_C_REVIEW", 0)
    qual = ((s+a)/total*100) if total > 0 else 0
    
    print("🎯 TIERS")
    print("-"*80)
    print(f"S (95-100): {s:6,} ({s/total*100 if total>0 else 0:5.1f}%)  {bar(s, total//4, 25)}")
    print(f"A (85-94):  {a:6,} ({a/total*100 if total>0 else 0:5.1f}%)  {bar(a, total//4, 25)}")
    print(f"B (70-84):  {b:6,} ({b/total*100 if total>0 else 0:5.1f}%)  {bar(b, total//4, 25)}")
    print(f"C (<70):    {c:6,} ({c/total*100 if total>0 else 0:5.1f}%)  {bar(c, total//4, 25)}")
    print(f"\n🏆 Quality: {qual:.1f}% (S+A) - Target: 50%+")
    if qual >= 50: print("   ✅ TARGET MET!")
    print()
    
    print("🔥 TOP CATEGORIES (TIER_A)")
    print("-"*80)
    cats = top_cats("TIER_A_EXCELLENT")
    if cats:
        for cat, cnt in cats: print(f"  {cat[:35]:35} {cnt:5,}")
    else: print("  None yet...")
    print()
    
    milestones = [10000, 25000, 50000, 75000, 100000]
    nxt = next((m for m in milestones if m > total), None)
    if nxt:
        m_rem = nxt - total
        if recent_rate > 0:
            m_hrs = m_rem / recent_rate
            print(f"🎯 NEXT: {nxt:,} EKMs ({m_rem:,} left, ~{m_hrs:.1f} hrs)\n")
    
    print("="*80)
    print(f"↻ Refresh: {REFRESH}s | Ctrl+C to stop")
    print("🎖️ AUTHORITY 11.0 | 100 SUBJECTS | 15 SOURCES")
    print("="*80)

def main():
    print("🎖️ Starting 100K Monitor...\n")
    time.sleep(2)
    try:
        while True:
            dashboard()
            time.sleep(REFRESH)
    except KeyboardInterrupt:
        tiers, total = count_tiers()
        print(f"\n\n🛑 Stopped\nFinal: {total:,} / {TARGET:,} EKMs")
        if total >= TARGET: print("🎯 ✅ COMPLETE!")

if __name__ == "__main__": main()