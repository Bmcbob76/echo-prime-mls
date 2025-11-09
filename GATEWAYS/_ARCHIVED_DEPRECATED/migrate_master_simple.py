"""
MIGRATE MASTER_EKM TO ORGANIZED
Simple fast migration with keyword-based categorization
Authority Level 11.0
"""

from pathlib import Path
import shutil

SOURCE = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/MASTER_EKM")
ORGANIZED = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")

CATEGORIES = {
    "phoenix": "phoenix_architecture", "healing": "phoenix_architecture",
    "ethical": "ethical_hacking", "hacking": "ethical_hacking",
    "exploit": "exploit_development", "hardware": "hardware_hacking",
    "automotive": "automotive_security", "python": "python_programming",
    "consciousness": "ai_consciousness", "llm": "llm_architectures",
    "embedded": "embedded_systems", "quantum": "quantum_computing",
    "blockchain": "blockchain_technology", "rust": "rust_programming",
    "kubernetes": "kubernetes_orchestration", "neural": "neural_networks"
}

def detect_category(content):
    content_lower = content.lower()
    for keyword, category in CATEGORIES.items():
        if keyword in content_lower:
            return category
    return "general_knowledge"

def calculate_score(content):
    score = 50
    words = len(content.split())
    if words > 500: score += 10
    if words > 1000: score += 10
    if '##' in content: score += 5
    if '```' in content: score += 5
    if len(content.split('\n')) > 50: score += 10
    return min(score, 84)

print("=" * 80)
print("MIGRATING MASTER_EKM TO ORGANIZED")
print("=" * 80)

ekms = list(SOURCE.glob("*.md"))
print(f"Found {len(ekms)} EKMs\n")

success = 0
for i, ekm_file in enumerate(ekms, 1):
    try:
        content = ekm_file.read_text(encoding='utf-8', errors='ignore')
        category = detect_category(content)
        score = calculate_score(content)
        tier = "TIER_B_GOOD" if score >= 70 else "TIER_C_REVIEW"
        
        dest_dir = ORGANIZED / tier / category
        dest_dir.mkdir(parents=True, exist_ok=True)
        shutil.move(str(ekm_file), str(dest_dir / ekm_file.name))
        success += 1
        
        if i % 100 == 0:
            print(f"[{i}/{len(ekms)}] Migrated...")
    except Exception as e:
        print(f"❌ {ekm_file.name}: {e}")

print(f"\n✅ Migrated {success}/{len(ekms)} EKMs")
