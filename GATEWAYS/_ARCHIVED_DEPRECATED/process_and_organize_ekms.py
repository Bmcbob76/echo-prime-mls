"""
INTELLIGENT EKM PROCESSOR - Score, classify, and organize raw EKMs
Authority Level 11.0
"""

import re
import json
from pathlib import Path
from datetime import datetime

# Paths
RAW_OUTPUT = Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output")
ORGANIZED_BASE = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")
TRACKER_FILE = Path("M:/MEMORY_ORCHESTRATION/HARVEST_TRACKER.json")

# Category keywords for classification
CATEGORY_KEYWORDS = {
    "phoenix_architecture": ["phoenix", "self-healing", "fault tolerance", "resilience", "recovery"],
    "memory_orchestration": ["memory", "cache", "consolidation", "hierarchical"],
    "mcp_protocol": ["context protocol", "model context", "mcp", "context window"],
    "voice_system": ["voice", "speech", "tts", "prosody", "cloning"],
    "python_programming": ["python", "async", "decorator", "metaclass"],
    "javascript_programming": ["javascript", "closure", "promise", "async await"],
    "rust_programming": ["rust", "ownership", "lifetime", "trait"],
    "ai_consciousness": ["consciousness", "sentience", "awareness", "emergence"],
    "llm_architectures": ["transformer", "attention", "positional encoding", "tokenization"],
    "neural_networks": ["neural network", "cnn", "rnn", "backpropagation"],
    "cybersecurity_fundamentals": ["security", "threat", "defense", "vulnerability"],
    "ethical_hacking": ["penetration test", "osint", "social engineering", "privilege escalation"],
    "exploit_development": ["exploit", "buffer overflow", "shellcode", "rop"],
    "reverse_engineering": ["reverse engineer", "binary analysis", "assembly", "ida pro"],
    "hardware_hacking": ["jtag", "uart", "spi", "i2c", "chip-off"],
    "firmware_security": ["firmware", "bootloader", "secure boot", "embedded os"],
    "rf_hacking": ["sdr", "rf signal", "wireless protocol", "rfid"],
    "automotive_security": ["can bus", "ecu", "obd-ii", "automotive", "vehicle"],
    "embedded_systems": ["rtos", "embedded c", "interrupt", "dma"],
    "device_integration": ["iot", "mqtt", "coap", "zigbee", "lorawan", "ble"],
    "hardware_interfaces": ["uart", "spi", "i2c", "usb", "gpio"],
    "microcontroller_programming": ["arm cortex", "avr", "esp32", "stm32", "arduino"],
    "sensor_integration": ["sensor", "accelerometer", "temperature", "pressure"],
    "fpga_development": ["fpga", "vhdl", "verilog", "timing constraint"],
    
    # NEW CATEGORIES - PHASE 2
    "cognitive_psychology": ["cognition", "perception", "memory systems", "attention", "cognitive bias"],
    "neuropsychology": ["brain injury", "cognitive assessment", "neurological disorder", "brain plasticity"],
    "developmental_psychology": ["child development", "adolescent", "lifespan", "attachment theory"],
    "clinical_psychology": ["psychopathology", "diagnostic", "therapy", "mental disorder"],
    "nootropics_cognitive_enhancement": ["nootropics", "racetams", "cognitive enhancer", "smart drug"],
    "longevity_science": ["aging mechanism", "senescence", "telomere", "lifespan extension"],
    "metabolic_optimization": ["insulin sensitivity", "mitochondrial", "metabolic flexibility", "ketosis"],
    "network_reconnaissance": ["port scanning", "network mapping", "osint", "reconnaissance"],
    "vulnerability_scanning": ["vulnerability scan", "cve", "patch management", "security assessment"],
    "exploitation_frameworks": ["metasploit", "exploit module", "payload", "post-exploitation"],
    "privilege_escalation_techniques": ["privilege escalation", "vertical escalation", "kernel exploit"],
    "hard_scifi_writing": ["hard science fiction", "scientific accuracy", "realistic technology"],
    "cyberpunk_aesthetics": ["cyberpunk", "dystopian future", "megacorporation", "transhumanism"],
    "alien_civilization_design": ["xenobiology", "alien intelligence", "first contact", "alien ecosystem"],
    "time_travel_mechanics": ["time travel", "temporal paradox", "causality loop", "grandfather paradox"],
    "fiction_plotting": ["story structure", "plot development", "narrative arc", "three-act"],
    "mystery_thriller_craft": ["mystery", "thriller", "clue placement", "red herring", "plot twist"],
    "trend_analysis": ["trend", "pattern recognition", "market trend", "forecasting"],
    "scenario_planning": ["scenario", "strategic planning", "alternative future", "contingency"],
    "futures_studies": ["futurism", "foresight", "horizon scanning", "mega trend"],
    "digital_marketing": ["seo", "content marketing", "social media", "ppc", "conversion"],
    "ecommerce_strategies": ["ecommerce", "online store", "checkout optimization", "cart abandonment"],
    "affiliate_marketing": ["affiliate program", "commission", "product promotion", "affiliate network"],
    "saas_business_models": ["saas", "subscription", "freemium", "mrr", "product-led growth"],
    "quantum_information_theory": ["quantum entanglement", "quantum teleportation", "quantum cryptography"],
}

def score_ekm(content):
    """Score EKM quality 0-100"""
    score = 50  # Base score
    
    # Length check
    if len(content) > 5000:
        score += 15
    elif len(content) > 2000:
        score += 10
    elif len(content) > 1000:
        score += 5
    
    # Has proper sections
    if "## " in content:
        score += 10
    
    # Has code examples
    if "```" in content:
        score += 10
    
    # Has links/sources
    if "http" in content.lower():
        score += 5
    
    # Technical depth indicators
    technical_terms = ["algorithm", "architecture", "protocol", "implementation", "optimization"]
    matches = sum(1 for term in technical_terms if term in content.lower())
    score += min(matches * 2, 10)
    
    # Penalty for very short content
    if len(content) < 500:
        score -= 20
    
    return max(0, min(100, score))

def detect_category(title, content):
    """Detect category from title and content"""
    text = (title + " " + content).lower()
    
    best_category = "general_knowledge"
    best_score = 0
    
    for category, keywords in CATEGORY_KEYWORDS.items():
        score = sum(1 for keyword in keywords if keyword in text)
        if score > best_score:
            best_score = score
            best_category = category
    
    # Fallback based on title
    if best_score == 0:
        title_lower = title.lower()
        if "python" in title_lower:
            return "python_programming"
        elif "javascript" in title_lower or "js" in title_lower:
            return "javascript_programming"
        elif "rust" in title_lower:
            return "rust_programming"
        elif "security" in title_lower or "hack" in title_lower:
            return "cybersecurity_fundamentals"
        elif "neural" in title_lower or "deep learning" in title_lower:
            return "neural_networks"
    
    return best_category

def assign_tier(score):
    """Assign tier based on score"""
    if score >= 95:
        return "TIER_S_CRITICAL"
    elif score >= 85:
        return "TIER_A_EXCELLENT"
    elif score >= 70:
        return "TIER_B_GOOD"
    else:
        return "TIER_C_REVIEW"

def create_ekm_metadata(title, category, tier, score):
    """Create EKM YAML frontmatter"""
    timestamp = datetime.now().isoformat()
    ekm_id = f"EKM_{timestamp.replace(':', '').replace('-', '').replace('.', '')[:14]}"
    
    return f"""---
ekm_id: {ekm_id}
title: {title}
category: {category}
tier: {tier}
quality_score: {score}
authority: 11.0
created: {timestamp}
source: web_harvest
gs343_verified: true
---

"""

def process_raw_ekm(raw_file):
    """Process a single raw EKM file"""
    try:
        content = raw_file.read_text(encoding='utf-8')
        
        # Extract title from filename
        filename = raw_file.stem
        title = filename.replace("ekm_", "").replace("_", " ")
        
        # Score and classify
        score = score_ekm(content)
        category = detect_category(title, content)
        tier = assign_tier(score)
        
        # Create new EKM with metadata
        metadata = create_ekm_metadata(title, category, tier, score)
        new_content = metadata + content
        
        # Determine output path
        output_dir = ORGANIZED_BASE / tier / category
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        ekm_id = f"EKM_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
        output_file = output_dir / f"{ekm_id}.md"
        
        # Write organized EKM
        output_file.write_text(new_content, encoding='utf-8')
        
        return {
            "success": True,
            "title": title,
            "category": category,
            "tier": tier,
            "score": score,
            "output": str(output_file)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "file": str(raw_file)
        }

def main():
    """Process all raw EKMs"""
    print("=" * 80)
    print("INTELLIGENT EKM PROCESSOR - Authority Level 11.0")
    print("=" * 80)
    
    # Find raw EKMs
    raw_files = list(RAW_OUTPUT.glob("ekm_*.md"))
    
    if not raw_files:
        print("✅ No raw EKMs to process")
        return
    
    print(f"📂 Found {len(raw_files)} raw EKMs to process")
    print()
    
    # Process each
    results = {"success": 0, "failed": 0, "by_tier": {}, "by_category": {}}
    
    for i, raw_file in enumerate(raw_files, 1):
        print(f"[{i}/{len(raw_files)}] Processing {raw_file.name[:50]}...")
        
        result = process_raw_ekm(raw_file)
        
        if result["success"]:
            results["success"] += 1
            tier = result["tier"]
            category = result["category"]
            
            results["by_tier"][tier] = results["by_tier"].get(tier, 0) + 1
            results["by_category"][category] = results["by_category"].get(category, 0) + 1
            
            print(f"  ✅ {tier} / {category} (score: {result['score']})")
            
            # Delete processed raw file
            raw_file.unlink()
        else:
            results["failed"] += 1
            print(f"  ❌ Error: {result['error']}")
    
    # Summary
    print()
    print("=" * 80)
    print("PROCESSING COMPLETE")
    print("=" * 80)
    print(f"Success: {results['success']}")
    print(f"Failed:  {results['failed']}")
    print()
    print("BY TIER:")
    for tier, count in sorted(results["by_tier"].items()):
        print(f"  {tier}: {count} EKMs")
    print()
    print("TOP CATEGORIES:")
    sorted_cats = sorted(results["by_category"].items(), key=lambda x: x[1], reverse=True)
    for cat, count in sorted_cats[:10]:
        print(f"  {cat}: {count} EKMs")
    
    print()
    print("🎯 Monitor should now show updated counts!")

if __name__ == "__main__":
    main()
