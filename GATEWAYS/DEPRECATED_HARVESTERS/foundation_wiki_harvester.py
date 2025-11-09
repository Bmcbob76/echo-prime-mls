"""
FOUNDATION EKM HARVESTER - Wikipedia Based (Like Your Working System)
Harvests from Wikipedia + optional vLLM enhancement
Authority Level 11.0
"""

import json
import requests
from pathlib import Path
from datetime import datetime
import time
import concurrent.futures
import threading
import wikipediaapi
from foundation_harvester_config import *

# Wikipedia
wiki_wiki = wikipediaapi.Wikipedia('ECHO_PRIME_Harvester/1.0', 'en')

# vLLM (optional enhancement)
VLLM_INSTANCES = [
    {"url": "http://localhost:8001/v1/completions", "name": "vLLM-1", "gpu": "0,1"},
    {"url": "http://localhost:8002/v1/completions", "name": "vLLM-2", "gpu": "0,1"},
    {"url": "http://localhost:8003/v1/completions", "name": "vLLM-3", "gpu": "0,1"}
]

class FoundationWikiHarvester:
    def __init__(self, worker_id: int, topics: list):
        self.worker_id = worker_id
        self.topics = topics
        self.output_dir = Path(RAW_OUTPUT) / f"worker{worker_id}"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.stats = {
            "worker_id": worker_id,
            "ekms_generated": 0,
            "topics_completed": 0,
            "errors": 0,
            "start_time": datetime.now().isoformat()
        }
        self.lock = threading.Lock()
        self.vllm_available = self.check_vllm()
    
    def check_vllm(self) -> bool:
        """Check if any vLLM instance is available"""
        for instance in VLLM_INSTANCES:
            try:
                response = requests.get(instance["url"].replace("/completions", "/models"), timeout=2)
                if response.status_code == 200:
                    print(f"[Worker {self.worker_id}] ✅ vLLM available: {instance['name']}")
                    return True
            except:
                pass
        print(f"[Worker {self.worker_id}] ⚠️ vLLM offline - Wikipedia-only mode")
        return False
    
    def fetch_wikipedia(self, topic: str) -> str:
        """Fetch Wikipedia article"""
        try:
            page = wiki_wiki.page(topic)
            if page.exists():
                return page.text[:5000]  # First 5000 chars
            return ""
        except:
            return ""
    
    def search_wikipedia(self, query: str, max_results: int = 3) -> list:
        """Search Wikipedia"""
        try:
            response = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params={
                    "action": "opensearch",
                    "search": query,
                    "limit": max_results,
                    "format": "json"
                },
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                titles = data[1] if len(data) > 1 else []
                return titles
            return []
        except:
            return []
    
    def enhance_with_vllm(self, content: str, topic: str) -> str:
        """Optional vLLM enhancement"""
        if not self.vllm_available:
            return content
        
        try:
            instance = VLLM_INSTANCES[self.worker_id % len(VLLM_INSTANCES)]
            prompt = f"""Educational article about {topic}. Improve clarity and add examples:

{content[:2000]}

Provide a clear, educational explanation."""

            response = requests.post(
                instance["url"],
                json={
                    "prompt": prompt,
                    "max_tokens": 800,
                    "temperature": 0.7
                },
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                enhanced = result['choices'][0]['text'].strip()
                return enhanced if enhanced else content
        except:
            pass
        
        return content
    
    def generate_ekm(self, domain: str, keyword: str, ekm_num: int) -> bool:
        """Generate EKM from Wikipedia"""
        try:
            # Search Wikipedia
            titles = self.search_wikipedia(keyword)
            if not titles:
                with self.lock:
                    self.stats["errors"] += 1
                return False
            
            # Fetch first result
            content = self.fetch_wikipedia(titles[0])
            if not content or len(content) < 100:
                with self.lock:
                    self.stats["errors"] += 1
                return False
            
            # Optional vLLM enhancement
            if self.vllm_available:
                content = self.enhance_with_vllm(content, keyword)
            
            ekm = {
                "id": f"FOUNDATION_{domain}_{ekm_num:06d}",
                "domain": domain,
                "keyword": keyword,
                "content": content,
                "tier": "FOUNDATION",
                "timestamp": datetime.now().isoformat(),
                "worker": self.worker_id,
                "source": f"Wikipedia: {titles[0]}",
                "enhanced": self.vllm_available,
                "tags": [domain, keyword, "foundation", "education", "wikipedia"]
            }
            
            # Save EKM
            filename = self.output_dir / f"{ekm['id']}.json"
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(ekm, f, indent=2, ensure_ascii=False)
            
            with self.lock:
                self.stats["ekms_generated"] += 1
            
            return True
            
        except Exception as e:
            with self.lock:
                self.stats["errors"] += 1
            return False
    
    def harvest_domain(self, domain: str):
        """Harvest all EKMs for a domain"""
        keywords = FOUNDATION_CATEGORIES[domain]
        ekms_per_keyword = EKMS_PER_DOMAIN // len(keywords)
        
        print(f"[Worker {self.worker_id}] Starting {domain}: {len(keywords)} keywords")
        
        ekm_counter = 0
        for keyword in keywords:
            for i in range(ekms_per_keyword):
                self.generate_ekm(domain, keyword, ekm_counter)
                ekm_counter += 1
                time.sleep(0.5)  # Rate limit Wikipedia
                
                if ekm_counter % 50 == 0:
                    print(f"[Worker {self.worker_id}] {domain}: {ekm_counter} EKMs")
        
        with self.lock:
            self.stats["topics_completed"] += 1
        
        print(f"[Worker {self.worker_id}] ✅ Completed {domain}: {ekm_counter} EKMs")
    
    def run(self):
        """Run harvesting"""
        print(f"[Worker {self.worker_id}] Starting Foundation Harvester")
        print(f"[Worker {self.worker_id}] Topics: {len(self.topics)}")
        
        for topic in self.topics:
            self.harvest_domain(topic)
        
        # Final stats
        self.stats["end_time"] = datetime.now().isoformat()
        stats_file = self.output_dir / "harvest_stats.json"
        with open(stats_file, 'w') as f:
            json.dump(self.stats, f, indent=2)
        
        print(f"\n[Worker {self.worker_id}] 🎯 COMPLETE: {self.stats['ekms_generated']} EKMs")

def main():
    print("="*80)
    print("FOUNDATION HARVESTER - Wikipedia Based")
    print("Authority Level 11.0")
    print("="*80)
    print(f"\nTarget: 30,000 Foundation EKMs from Wikipedia")
    print(f"Workers: 3 parallel harvesters")
    print(f"vLLM Enhancement: Optional (if running)")
    print("="*80)
    
    # Split topics across 3 workers
    all_topics = list(FOUNDATION_CATEGORIES.keys())
    chunks = [all_topics[i::3] for i in range(3)]
    
    harvesters = [
        FoundationWikiHarvester(0, chunks[0]),
        FoundationWikiHarvester(1, chunks[1]),
        FoundationWikiHarvester(2, chunks[2])
    ]
    
    # Run in parallel
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
        futures = [executor.submit(h.run) for h in harvesters]
        concurrent.futures.wait(futures)
    
    # Combined stats
    total = sum(h.stats["ekms_generated"] for h in harvesters)
    errors = sum(h.stats["errors"] for h in harvesters)
    
    print("\n" + "="*80)
    print("🔥 HARVEST COMPLETE")
    print("="*80)
    print(f"Total EKMs: {total}")
    print(f"Total Errors: {errors}")
    print("="*80)

if __name__ == "__main__":
    main()
