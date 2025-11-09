"""
DUAL-GPU FOUNDATION EKM HARVESTER
Math + Basic Knowledge - 30,000 EKMs Target
Authority Level 11.0
"""

import json
import requests
from pathlib import Path
from datetime import datetime
import time
import concurrent.futures
import threading
from foundation_harvester_config import *

# Ollama configuration
OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5-coder:7b"

class FoundationHarvester:
    def __init__(self, gpu_id: int, topics: list):
        self.gpu_id = gpu_id
        self.topics = topics
        self.output_dir = Path(RAW_OUTPUT) / f"gpu{gpu_id}"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.stats = {
            "gpu_id": gpu_id,
            "ekms_generated": 0,
            "topics_completed": 0,
            "errors": 0,
            "start_time": datetime.now().isoformat()
        }
        self.lock = threading.Lock()
    
    def generate_ekm(self, domain: str, keyword: str, ekm_num: int):
        """Generate single EKM for a domain/keyword"""
        max_retries = 3
        
        for attempt in range(max_retries):
            try:
                prompt = f"""Create a comprehensive educational article about: {keyword} in {domain.replace('_', ' ')}

Write a clear, informative explanation suitable for students learning this topic.
Include:
1. Clear definition
2. Key concepts
3. Examples
4. Common applications or uses
5. Important tips or things to remember

Make it educational, accurate, and easy to understand."""

                response = requests.post(
                    f"{OLLAMA_URL}/api/generate",
                    json={
                        "model": OLLAMA_MODEL,
                        "prompt": prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.7,
                            "top_p": 0.9
                        }
                    },
                    timeout=180  # Increased to 3 minutes
                )
                
                if response.status_code == 200:
                    content = response.json().get("response", "")
                    
                    ekm = {
                        "id": f"FOUNDATION_{domain}_{ekm_num:06d}",
                        "domain": domain,
                        "keyword": keyword,
                        "content": content,
                        "tier": "FOUNDATION",
                        "timestamp": datetime.now().isoformat(),
                        "gpu": self.gpu_id,
                        "tags": [domain, keyword, "foundation", "education"]
                    }
                    
                    # Save EKM
                    filename = self.output_dir / f"{ekm['id']}.json"
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(ekm, f, indent=2, ensure_ascii=False)
                    
                    with self.lock:
                        self.stats["ekms_generated"] += 1
                    
                    return True
                else:
                    if attempt < max_retries - 1:
                        time.sleep(2)
                        continue
                    with self.lock:
                        self.stats["errors"] += 1
                    return False
                    
            except Exception as e:
                if attempt < max_retries - 1:
                    print(f"GPU {self.gpu_id} Retry {attempt+1}: {e}")
                    time.sleep(5)
                    continue
                else:
                    print(f"GPU {self.gpu_id} Error (final): {e}")
                    with self.lock:
                        self.stats["errors"] += 1
                    return False
        
        return False
    
    def harvest_domain(self, domain: str):
        """Harvest all EKMs for a domain"""
        keywords = FOUNDATION_CATEGORIES[domain]
        ekms_per_keyword = EKMS_PER_DOMAIN // len(keywords)
        
        print(f"[GPU {self.gpu_id}] Starting {domain}: {len(keywords)} keywords, {ekms_per_keyword} EKMs each")
        
        ekm_counter = 0
        for keyword in keywords:
            for i in range(ekms_per_keyword):
                self.generate_ekm(domain, keyword, ekm_counter)
                ekm_counter += 1
                
                # Progress update every 50 EKMs
                if ekm_counter % 50 == 0:
                    print(f"[GPU {self.gpu_id}] {domain}: {ekm_counter} EKMs generated")
        
        with self.lock:
            self.stats["topics_completed"] += 1
        
        print(f"[GPU {self.gpu_id}] ✅ Completed {domain}: {ekm_counter} EKMs")
    
    def run(self):
        """Run harvesting for all assigned topics"""
        print(f"[GPU {self.gpu_id}] Starting Foundation Harvester")
        print(f"[GPU {self.gpu_id}] Topics: {len(self.topics)}")
        
        # Warmup test
        print(f"[GPU {self.gpu_id}] Warming up Ollama...")
        try:
            test_response = requests.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": "Test",
                    "stream": False
                },
                timeout=180
            )
            if test_response.status_code == 200:
                print(f"[GPU {self.gpu_id}] ✅ Ollama ready")
            else:
                print(f"[GPU {self.gpu_id}] ⚠️ Ollama warmup failed, continuing anyway")
        except Exception as e:
            print(f"[GPU {self.gpu_id}] ⚠️ Ollama warmup error: {e}")
        
        for topic in self.topics:
            self.harvest_domain(topic)
        
        # Final stats
        self.stats["end_time"] = datetime.now().isoformat()
        self.stats["total_topics"] = len(self.topics)
        
        stats_file = self.output_dir / "harvest_stats.json"
        with open(stats_file, 'w') as f:
            json.dump(self.stats, f, indent=2)
        
        print(f"\n[GPU {self.gpu_id}] 🎯 HARVEST COMPLETE")
        print(f"[GPU {self.gpu_id}] EKMs Generated: {self.stats['ekms_generated']}")
        print(f"[GPU {self.gpu_id}] Topics: {self.stats['topics_completed']}/{len(self.topics)}")
        print(f"[GPU {self.gpu_id}] Errors: {self.stats['errors']}")

def main():
    print("="*80)
    print("DUAL-GPU FOUNDATION EKM HARVESTER")
    print("Authority Level 11.0 - Commander Bobby Don McWilliams II")
    print("="*80)
    print(f"\nTarget: 30,000 Foundation EKMs")
    print(f"GPU 0: {len(GPU_0_TOPICS)} math/science domains")
    print(f"GPU 1: {len(GPU_1_TOPICS)} knowledge/practical domains")
    print(f"\nOutput: {RAW_OUTPUT}")
    print("="*80)
    
    # Create harvesters
    harvester_0 = FoundationHarvester(0, GPU_0_TOPICS)
    harvester_1 = FoundationHarvester(1, GPU_1_TOPICS)
    
    # Start both GPUs concurrently
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as executor:
        future_0 = executor.submit(harvester_0.run)
        future_1 = executor.submit(harvester_1.run)
        
        # Wait for completion
        concurrent.futures.wait([future_0, future_1])
    
    # Combined stats
    total_ekms = harvester_0.stats["ekms_generated"] + harvester_1.stats["ekms_generated"]
    total_errors = harvester_0.stats["errors"] + harvester_1.stats["errors"]
    
    print("\n" + "="*80)
    print("🔥 FOUNDATION HARVEST COMPLETE")
    print("="*80)
    print(f"Total EKMs: {total_ekms}")
    print(f"Total Errors: {total_errors}")
    print(f"Success Rate: {(total_ekms/(total_ekms+total_errors)*100):.1f}%")
    print("="*80)

if __name__ == "__main__":
    main()
