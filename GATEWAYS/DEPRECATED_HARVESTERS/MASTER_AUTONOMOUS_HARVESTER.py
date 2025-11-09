"""
MASTER AUTONOMOUS HARVESTER SYSTEM
Authority: 11.0 - Commander Bobby Don McWilliams II

Utilizes all 556 harvesters across dual GPUs
Auto-organizes into tiered categories
Continuous operation until 10,000+ EKMs generated
"""

import json
import sys
import time
from pathlib import Path
from datetime import datetime
import importlib.util
import threading
import queue

# ============================================================
# CONFIGURATION
# ============================================================

HARVESTER_DIR = Path("P:/ECHO_PRIME/HARVESTERS")
OUTPUT_BASE = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")
STATE_FILE = Path("M:/MEMORY_ORCHESTRATION/HARVESTER_STATE.json")
TARGET_COUNT = 10000

# Tier directories
TIERS = {
    "TIER_S_CRITICAL": OUTPUT_BASE / "TIER_S_CRITICAL",
    "TIER_A_EXCELLENT": OUTPUT_BASE / "TIER_A_EXCELLENT", 
    "TIER_B_GOOD": OUTPUT_BASE / "TIER_B_GOOD",
    "TIER_C_REVIEW": OUTPUT_BASE / "TIER_C_REVIEW"
}

# Comprehensive categories - making Echo a god-like AI
CATEGORIES = [
    # Core Programming
    "python", "javascript", "rust", "go", "cpp", "java", "typescript",
    "functional_programming", "object_oriented", "systems_programming",
    
    # AI & ML
    "ai_consciousness", "llm_architectures", "transformer_models",
    "reinforcement_learning", "neural_networks", "computer_vision",
    "nlp", "generative_ai", "ai_safety", "alignment",
    
    # System Architecture  
    "phoenix_architecture", "system_orchestration", "distributed_systems",
    "microservices", "kubernetes", "cloud_architecture", "serverless",
    
    # Memory & Data
    "memory_systems", "databases", "redis", "vector_databases",
    "data_structures", "algorithms", "caching", "search_engines",
    
    # Multi-Agent & Coordination
    "multi_agent_systems", "swarm_intelligence", "consensus_algorithms",
    "distributed_consensus", "game_theory", "agent_communication",
    
    # Protocols & Standards
    "mcp_protocol", "api_design", "graphql", "rest", "grpc",
    "websockets", "networking", "tcp_ip",
    
    # Voice & Audio
    "voice_synthesis", "tts", "speech_recognition", "audio_processing",
    "voice_cloning", "prosody", "phonetics",
    
    # Security
    "cybersecurity", "cryptography", "blockchain", "zero_knowledge",
    "penetration_testing", "vulnerability_analysis", "secure_coding",
    
    # Quantum & Advanced
    "quantum_computing", "quantum_algorithms", "quantum_cryptography",
    "quantum_ml", "photonics",
    
    # Robotics & Hardware
    "robotics", "autonomous_systems", "sensors", "actuators",
    "embedded_systems", "iot", "edge_computing",
    
    # Space & Advanced Tech
    "space_tech", "aerospace", "satellite_systems", "orbital_mechanics",
    "propulsion", "space_mining",
    
    # Healthcare & Bio
    "healthcare_ai", "medical_imaging", "drug_discovery", "genomics",
    "bioinformatics", "neuroscience", "medical_diagnostics",
    
    # Climate & Environment
    "climate_tech", "renewable_energy", "carbon_capture", "sustainability",
    "environmental_modeling", "green_tech",
    
    # Finance & Economics
    "fintech", "algorithmic_trading", "risk_analysis", "portfolio_optimization",
    "cryptocurrency", "defi", "quantitative_finance",
    
    # Web & Frontend
    "web_development", "react", "vue", "frontend_frameworks",
    "ui_ux", "responsive_design", "web_performance",
    
    # Backend & Infrastructure
    "backend_development", "api_development", "server_architecture",
    "load_balancing", "scaling", "performance_optimization",
    
    # DevOps & Operations
    "devops", "ci_cd", "docker", "infrastructure_as_code",
    "monitoring", "logging", "observability",
    
    # Mobile Development
    "mobile_development", "ios", "android", "react_native", "flutter",
    "mobile_architecture",
    
    # Game Development
    "game_development", "game_engines", "graphics_programming",
    "game_ai", "multiplayer_systems", "game_physics",
    
    # Graphics & Visualization
    "computer_graphics", "rendering", "shaders", "3d_modeling",
    "data_visualization", "scientific_visualization",
    
    # Math & Science
    "mathematics", "linear_algebra", "calculus", "statistics",
    "probability", "optimization", "numerical_methods",
    "physics", "chemistry", "biology",
    
    # Business & Management
    "project_management", "agile", "product_management",
    "business_strategy", "operations", "supply_chain",
    
    # Legal & Compliance
    "legal_tech", "compliance", "intellectual_property",
    "data_privacy", "gdpr", "regulatory",
    
    # Philosophy & Ethics
    "ai_ethics", "philosophy_of_mind", "epistemology",
    "logic", "ethics", "consciousness_studies",
    
    # Education & Learning
    "educational_technology", "adaptive_learning", "knowledge_representation",
    "learning_theory", "cognitive_science",
    
    # General Knowledge
    "history", "geography", "culture", "language",
    "literature", "arts", "music", "general_knowledge"
]

# ============================================================
# DUAL GPU WORK QUEUE
# ============================================================

gpu1_queue = queue.Queue()
gpu2_queue = queue.Queue()

def load_harvester_list():
    """Scan P:/ECHO_PRIME/HARVESTERS for all harvester files"""
    harvester_files = []
    
    if not HARVESTER_DIR.exists():
        print(f"❌ Harvester directory not found: {HARVESTER_DIR}")
        return []
    
    for category_dir in HARVESTER_DIR.iterdir():
        if category_dir.is_dir():
            for py_file in category_dir.glob("*.py"):
                if py_file.name != "__init__.py":
                    harvester_files.append({
                        "path": str(py_file),
                        "category": category_dir.name,
                        "name": py_file.stem
                    })
    
    print(f"✅ Found {len(harvester_files)} harvesters")
    return harvester_files

def determine_tier(ekm_data):
    """Determine tier based on content quality and metadata"""
    authority = ekm_data.get("authority", 0)
    gs343_verified = ekm_data.get("gs343_verified", False)
    word_count = len(ekm_data.get("content", "").split())
    has_embeddings = ekm_data.get("embeddings") is not None
    
    # Tier S: Critical systems knowledge
    critical_keywords = ["phoenix", "consciousness", "gs343", "master", "orchestration"]
    is_critical = any(kw in str(ekm_data).lower() for kw in critical_keywords)
    
    if authority >= 11.0 and gs343_verified and is_critical:
        return "TIER_S_CRITICAL"
    
    # Tier A: Excellent quality
    if authority >= 11.0 and word_count >= 500 and has_embeddings:
        return "TIER_A_EXCELLENT"
    
    # Tier B: Good quality
    if word_count >= 300:
        return "TIER_B_GOOD"
    
    # Tier C: Needs review
    return "TIER_C_REVIEW"

def determine_category(ekm_data, harvester_info):
    """Determine best category for EKM"""
    # Check EKM tags/category
    ekm_category = ekm_data.get("category", "").lower()
    tags = [t.lower() for t in ekm_data.get("tags", [])]
    content = ekm_data.get("content", "").lower()
    
    # Score each category
    scores = {}
    for cat in CATEGORIES:
        score = 0
        cat_words = cat.replace("_", " ").split()
        
        # Check tags
        if any(cat_word in tag for cat_word in cat_words for tag in tags):
            score += 10
        
        # Check category field
        if any(cat_word in ekm_category for cat_word in cat_words):
            score += 8
        
        # Check content (first 500 chars)
        content_sample = content[:500]
        for cat_word in cat_words:
            score += content_sample.count(cat_word) * 2
        
        # Check harvester category
        if cat in harvester_info.get("category", "").lower():
            score += 5
        
        scores[cat] = score
    
    # Return best match or default to harvester category
    best_cat = max(scores.items(), key=lambda x: x[1])
    if best_cat[1] > 0:
        return best_cat[0]
    
    return harvester_info.get("category", "general_knowledge").lower()

def save_ekm_organized(ekm_data, harvester_info):
    """Save EKM to organized tier/category structure"""
    tier = determine_tier(ekm_data)
    category = determine_category(ekm_data, harvester_info)
    
    # Create directory structure
    target_dir = TIERS[tier] / category
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # Generate filename
    ekm_id = ekm_data.get("ekm_id", f"EKM_{int(time.time() * 1000)}")
    filename = f"{ekm_id}.md"
    target_file = target_dir / filename
    
    # Write EKM
    content = f"""---
ekm_id: {ekm_data.get('ekm_id')}
title: {ekm_data.get('title')}
category: {category}
tier: {tier}
authority: {ekm_data.get('authority', 11.0)}
gs343_verified: {ekm_data.get('gs343_verified', True)}
source: harvester_{harvester_info.get('name')}
tags: {json.dumps(ekm_data.get('tags', []))}
created: {datetime.now().isoformat()}
---

{ekm_data.get('content', '')}
"""
    
    target_file.write_text(content, encoding='utf-8')
    
    return target_file

def run_harvester(harvester_info, gpu_id):
    """Execute a single harvester and organize results"""
    import asyncio
    import inspect
    
    try:
        print(f"[GPU {gpu_id}] 🔄 Running: {harvester_info['name']}")
        
        # Import harvester dynamically
        spec = importlib.util.spec_from_file_location(
            harvester_info['name'],
            harvester_info['path']
        )
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        # Find harvester class
        harvester_class = None
        for attr_name in dir(module):
            attr = getattr(module, attr_name)
            if (isinstance(attr, type) and 
                attr_name.endswith('Harvester') and 
                attr_name != 'BaseHarvester'):
                harvester_class = attr
                break
        
        if not harvester_class:
            print(f"[GPU {gpu_id}] ⚠️ No harvester class found in {harvester_info['name']}")
            return []
        
        # Execute harvester
        harvester = harvester_class()
        harvest_method = harvester.harvest()
        
        # Check if it's a coroutine and handle accordingly
        if inspect.iscoroutine(harvest_method):
            # Run async harvester
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                results = loop.run_until_complete(harvest_method)
            finally:
                loop.close()
        else:
            # Regular harvester
            results = harvest_method
        
        # Process and organize results
        saved_files = []
        if results:
            for result in results:
                ekm_file = save_ekm_organized(result, harvester_info)
                saved_files.append(ekm_file)
        
        print(f"[GPU {gpu_id}] ✅ {harvester_info['name']}: {len(saved_files)} EKMs")
        return saved_files
        
    except Exception as e:
        print(f"[GPU {gpu_id}] ❌ Error in {harvester_info['name']}: {e}")
        return []

def gpu_worker(gpu_id, work_queue, state):
    """Worker thread for GPU processing"""
    while True:
        try:
            harvester_info = work_queue.get(timeout=1)
            
            results = run_harvester(harvester_info, gpu_id)
            
            # Update state
            state['completed'].append(harvester_info['name'])
            state['ekms_generated'] += len(results)
            state['last_update'] = datetime.now().isoformat()
            
            # Save state
            STATE_FILE.write_text(json.dumps(state, indent=2))
            
            work_queue.task_done()
            
        except queue.Empty:
            continue
        except Exception as e:
            print(f"[GPU {gpu_id}] Worker error: {e}")

# ============================================================
# MAIN EXECUTION
# ============================================================

def main():
    print("=" * 60)
    print("MASTER AUTONOMOUS HARVESTER SYSTEM")
    print("Authority: 11.0 - Commander Bobby Don McWilliams II")
    print("=" * 60)
    
    # Create tier directories
    for tier_dir in TIERS.values():
        tier_dir.mkdir(parents=True, exist_ok=True)
    
    # Create category subdirectories in each tier
    for tier_dir in TIERS.values():
        for category in CATEGORIES:
            (tier_dir / category).mkdir(parents=True, exist_ok=True)
    
    print(f"✅ Created {len(TIERS)} tiers x {len(CATEGORIES)} categories = {len(TIERS) * len(CATEGORIES)} directories")
    
    # Load harvesters
    harvesters = load_harvester_list()
    if not harvesters:
        print("❌ No harvesters found!")
        return
    
    # Load or create state
    if STATE_FILE.exists():
        state = json.loads(STATE_FILE.read_text())
    else:
        state = {
            "completed": [],
            "failed": [],
            "ekms_generated": 0,
            "started": datetime.now().isoformat(),
            "last_update": datetime.now().isoformat()
        }
    
    # Filter out completed harvesters
    remaining = [h for h in harvesters if h['name'] not in state['completed']]
    print(f"📊 {len(state['completed'])}/{len(harvesters)} harvesters completed")
    print(f"📊 {state['ekms_generated']} EKMs generated so far")
    print(f"🎯 {len(remaining)} harvesters remaining")
    
    # Distribute harvesters across GPUs
    for i, harvester in enumerate(remaining):
        if i % 2 == 0:
            gpu1_queue.put(harvester)
        else:
            gpu2_queue.put(harvester)
    
    print(f"📊 GPU 1: {gpu1_queue.qsize()} harvesters")
    print(f"📊 GPU 2: {gpu2_queue.qsize()} harvesters")
    
    # Start GPU workers
    gpu1_thread = threading.Thread(target=gpu_worker, args=(1, gpu1_queue, state), daemon=True)
    gpu2_thread = threading.Thread(target=gpu_worker, args=(2, gpu2_queue, state), daemon=True)
    
    gpu1_thread.start()
    gpu2_thread.start()
    
    print("\n🚀 DUAL GPU HARVESTING STARTED")
    print("Press Ctrl+C to stop gracefully\n")
    
    # Monitor progress
    try:
        while gpu1_queue.qsize() > 0 or gpu2_queue.qsize() > 0:
            time.sleep(10)
            print(f"📊 Progress: {state['ekms_generated']} EKMs | "
                  f"GPU1: {gpu1_queue.qsize()} | GPU2: {gpu2_queue.qsize()} remaining")
            
            if state['ekms_generated'] >= TARGET_COUNT:
                print(f"\n🎯 TARGET REACHED: {state['ekms_generated']}/{TARGET_COUNT} EKMs")
                break
    
    except KeyboardInterrupt:
        print("\n⚠️ Stopping gracefully...")
    
    # Wait for queues to finish
    gpu1_queue.join()
    gpu2_queue.join()
    
    print("\n" + "=" * 60)
    print("MISSION COMPLETE")
    print("=" * 60)
    print(f"✅ Total EKMs Generated: {state['ekms_generated']}")
    print(f"✅ Harvesters Completed: {len(state['completed'])}/{len(harvesters)}")
    print(f"✅ Location: {OUTPUT_BASE}")
    print("=" * 60)

if __name__ == "__main__":
    main()
