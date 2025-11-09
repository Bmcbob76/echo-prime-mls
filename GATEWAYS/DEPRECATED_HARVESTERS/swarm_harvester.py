"""
MULTI-GPU SWARM HARVESTER
Utilizes Qwen2.5-Coder-32B-AWQ across both GPUs for maximum parallel throughput
Authority Level 11.0
"""

import json
import requests
from pathlib import Path
from datetime import datetime
import time
import random
import subprocess
import concurrent.futures
from typing import List, Dict, Optional
import threading
from queue import Queue
import torch

# Paths
RAW_OUTPUT = Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output")
ORGANIZED = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")
MODEL_PATH = Path("O:/ECHO_XV4_MODELS/Qwen2.5-Coder-32B-Instruct-AWQ")
ORGANIZER_SCRIPT = Path("P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS/process_and_organize_ekms.py")
PYTHON = "H:/Tools/python.exe"

# Ollama Swarm Configuration (3 instances)
OLLAMA_URL = "http://localhost"
OLLAMA_MODEL = "qwen2.5-coder:latest"
VLLM_INSTANCES = [
    {"port": 11434, "gpu": "0,1", "name": "Ollama-1"},
    {"port": 11435, "gpu": "0,1", "name": "Ollama-2"},
    {"port": 11436, "gpu": "0,1", "name": "Ollama-3"},
]

# Subject categories (expanded)
SUBJECT_CATEGORIES = {
    "phoenix_architecture": [
        "self-healing systems", "fault tolerance patterns", "resilience engineering",
        "circuit breaker pattern", "graceful degradation", "automatic recovery",
        "chaos engineering", "health monitoring", "disaster recovery", "redundancy"
    ],
    "ethical_hacking": [
        "penetration testing methodology", "privilege escalation techniques",
        "lateral movement", "OSINT techniques", "social engineering tactics",
        "exploitation frameworks", "post-exploitation", "vulnerability assessment",
        "red team operations", "security auditing"
    ],
    "hardware_hacking": [
        "JTAG debugging", "UART interface", "SPI protocol", "I2C communication",
        "firmware extraction", "chip-off forensics", "side-channel attacks",
        "power glitching", "hardware reverse engineering", "PCB analysis"
    ],
    "automotive_security": [
        "CAN bus hacking", "ECU exploitation", "OBD-II security",
        "keyless entry vulnerabilities", "infotainment hacking", "V2X security",
        "autonomous vehicle security", "connected car threats", "Tesla security"
    ],
    "exploit_development": [
        "buffer overflow exploitation", "return-oriented programming",
        "heap spraying", "format string vulnerabilities", "shellcode development",
        "bypass techniques", "exploit mitigation", "zero-day research"
    ],
    "reverse_engineering": [
        "static analysis", "dynamic analysis", "IDA Pro techniques",
        "Ghidra workflows", "binary patching", "code obfuscation",
        "anti-debugging", "malware analysis", "protocol reverse engineering"
    ],
    "python_programming": [
        "async await patterns", "decorators", "metaclasses", "generators",
        "context managers", "multiprocessing", "type hints", "asyncio",
        "memory management", "performance optimization", "concurrent programming"
    ],
    "ai_consciousness": [
        "artificial consciousness models", "machine sentience", "emergent behavior",
        "self-awareness in AI", "integrated information theory", "computational qualia",
        "phenomenology of AI", "AGI architectures", "consciousness metrics"
    ],
    "llm_architectures": [
        "transformer architecture", "attention mechanisms", "BERT models",
        "GPT architecture", "positional encoding", "tokenization strategies",
        "fine-tuning techniques", "prompt engineering", "few-shot learning", "RLHF"
    ],
    "embedded_systems": [
        "RTOS development", "bare metal programming", "interrupt handling",
        "DMA operations", "power management", "bootloader development",
        "embedded Linux", "FreeRTOS", "memory-mapped IO", "watchdog timers"
    ],
    "quantum_computing": [
        "quantum algorithms", "qubit architectures", "quantum entanglement",
        "quantum error correction", "Shor's algorithm", "Grover's algorithm",
        "quantum supremacy", "quantum annealing", "quantum cryptography"
    ],
    "blockchain_technology": [
        "smart contract security", "DeFi protocols", "consensus mechanisms",
        "proof of work", "proof of stake", "layer 2 solutions",
        "blockchain vulnerabilities", "tokenomics", "cross-chain bridges"
    ],
    "rust_programming": [
        "ownership system", "borrowing rules", "lifetime parameters",
        "unsafe Rust", "macro system", "async Rust", "zero-cost abstractions",
        "memory safety", "concurrency patterns", "embedded Rust"
    ],
    "kubernetes_orchestration": [
        "pod management", "service mesh", "ingress controllers",
        "persistent volumes", "stateful sets", "helm charts",
        "custom resource definitions", "operators", "cluster security"
    ],
    "neural_networks": [
        "backpropagation", "activation functions", "CNN architectures",
        "RNN and LSTM", "attention mechanisms", "transfer learning",
        "adversarial training", "neural architecture search", "model compression"
    ]
}


class SwarmHarvester:
    """Multi-GPU swarm harvester with local LLM instances"""
    
    def __init__(self, target_ekms=10000, max_workers=12):
        self.target_ekms = target_ekms
        self.max_workers = max_workers  # Parallel requests across instances
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        RAW_OUTPUT.mkdir(parents=True, exist_ok=True)
        
        self.harvested_this_session = 0
        self.organized_count = 0
        self.stats_lock = threading.Lock()
        
        # GPU info
        self.check_gpus()
        
        # vLLM instances status
        self.instances_ready = []
        self.instance_queue = Queue()
        
        print("\n" + "=" * 80)
        print("🔍 CHECKING VLLM INSTANCES...")
        print("=" * 80)
        self.check_vllm_instances()
    
    def check_gpus(self):
        """Check available GPUs"""
        if torch.cuda.is_available():
            self.gpu_count = torch.cuda.device_count()
            print("\n" + "=" * 80)
            print("🎮 GPU DETECTION")
            print("=" * 80)
            for i in range(self.gpu_count):
                gpu_name = torch.cuda.get_device_name(i)
                gpu_mem = torch.cuda.get_device_properties(i).total_memory / 1024**3
                print(f"GPU {i}: {gpu_name} ({gpu_mem:.1f}GB)")
        else:
            print("⚠️ No CUDA GPUs detected")
            self.gpu_count = 0
    
    def check_vllm_instances(self):
        """Check which vLLM instances are running"""
        for instance in VLLM_INSTANCES:
            try:
                url = f"http://localhost:{instance['port']}/v1/models"
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    self.instances_ready.append(instance)
                    self.instance_queue.put(instance)
                    print(f"✅ {instance['name']} (port {instance['port']})")
            except:
                print(f"❌ {instance['name']} (port {instance['port']}) - OFFLINE")
        
        print("=" * 80)
        print(f"\n✅ {len(self.instances_ready)}/{len(VLLM_INSTANCES)} instances ready")
        
        if len(self.instances_ready) == 0:
            print("\n⚠️ WARNING: No vLLM instances running!")
            print("To start instances, run:")
            print("P:\\ECHO_PRIME\\MLS_CLEAN\\PRODUCTION\\GATEWAYS\\start_vllm_swarm.bat")
    
    def get_instance(self) -> Dict:
        """Get next available instance (round-robin)"""
        if not self.instances_ready:
            return None
        instance = self.instance_queue.get()
        return instance
    
    def return_instance(self, instance: Dict):
        """Return instance to queue"""
        self.instance_queue.put(instance)
    
    def count_organized_ekms(self) -> int:
        """Count organized EKMs"""
        total = 0
        for tier in ["TIER_S_CRITICAL", "TIER_A_EXCELLENT", "TIER_B_GOOD", "TIER_C_REVIEW"]:
            tier_path = ORGANIZED / tier
            if tier_path.exists():
                total += len(list(tier_path.rglob("EKM_*.md")))
        return total
    
    def count_raw_ekms(self) -> int:
        """Count raw EKMs"""
        return len(list(RAW_OUTPUT.glob("ekm_*.md")))
    
    def generate_topic(self, category: str, keyword: str) -> str:
        """Generate enhanced topic"""
        templates = [
            f"{keyword} - comprehensive guide",
            f"{keyword} - advanced techniques",
            f"{keyword} - security considerations",
            f"{keyword} - best practices",
            f"{keyword} - implementation patterns",
            f"{keyword} - practical applications",
            f"{keyword} - deep technical dive",
            f"{keyword} - real-world examples",
            f"{keyword} - optimization strategies",
            f"{keyword} - common vulnerabilities"
        ]
        return random.choice(templates)
    
    def search_wikipedia(self, query: str) -> List[Dict]:
        """Search Wikipedia"""
        try:
            api_url = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'list': 'search',
                'srsearch': query,
                'format': 'json',
                'srlimit': 5
            }
            
            response = requests.get(api_url, params=params, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return []
            
            data = response.json()
            results = []
            
            for item in data.get('query', {}).get('search', [])[:3]:
                title = item['title']
                snippet = item['snippet'].replace('<span class="searchmatch">', '').replace('</span>', '')
                results.append({
                    'title': title,
                    'url': f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                    'snippet': snippet
                })
            
            return results
        except:
            return []
    
    def fetch_wikipedia_content(self, title: str) -> str:
        """Fetch Wikipedia content"""
        try:
            api_url = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'prop': 'extracts',
                'exintro': False,
                'explaintext': True,
                'titles': title,
                'format': 'json'
            }
            
            response = requests.get(api_url, params=params, headers=self.headers, timeout=15)
            data = response.json()
            pages = data.get('query', {}).get('pages', {})
            
            for page_id, page_data in pages.items():
                if 'extract' in page_data:
                    return page_data['extract'][:6000]
            return ""
        except:
            return ""
    
    def enhance_with_vllm(self, instance: Dict, topic: str, raw_content: str) -> str:
        """Enhance content using vLLM instance"""
        try:
            url = f"http://localhost:{instance['port']}/v1/completions"
            
            prompt = f"""Create a comprehensive technical knowledge module on: {topic}

Source material:
{raw_content[:3000]}

Generate a detailed, technically accurate expansion covering:
1. Core concepts and principles
2. Technical implementation details
3. Security considerations
4. Best practices and patterns
5. Common pitfalls and solutions
6. Real-world applications
7. Advanced techniques

Keep it concise (600-1000 words), technical, and practical."""

            response = requests.post(
                url,
                json={
                    "model": "Qwen2.5-Coder-32B-Instruct-AWQ",
                    "prompt": prompt,
                    "max_tokens": 1500,
                    "temperature": 0.7,
                    "top_p": 0.9
                },
                timeout=90
            )
            
            if response.status_code == 200:
                result = response.json()
                enhanced = result['choices'][0]['text'].strip()
                return enhanced if enhanced else raw_content
            
            return raw_content
            
        except Exception as e:
            print(f"  ⚠️ Enhancement failed: {e}")
            return raw_content
    
    def harvest_topic(self, topic: str, category: str) -> Optional[str]:
        """Harvest single topic with vLLM enhancement"""
        instance = self.get_instance()
        
        try:
            # Wikipedia search
            results = self.search_wikipedia(topic)
            if not results:
                return None
            
            # Build raw content
            raw_content = f"Topic: {topic}\n\n"
            for result in results:
                raw_content += f"{result['title']}\n{result['snippet']}\n\n"
            
            # Fetch first article
            if results:
                full_content = self.fetch_wikipedia_content(results[0]['title'])
                raw_content += f"\n{full_content}\n"
            
            # vLLM Enhancement (if instance available)
            if instance:
                enhanced_content = self.enhance_with_vllm(instance, topic, raw_content)
            else:
                enhanced_content = raw_content
            
            # Build EKM
            ekm_content = f"""# {topic}

**Category:** {category}
**Harvested:** {datetime.now().isoformat()}
**Authority:** 11.0
**Enhanced:** {'vLLM Qwen2.5-Coder-32B-AWQ' if instance else 'Wikipedia Only'}
**GPU Instance:** {instance['name'] if instance else 'N/A'}

---

{enhanced_content}

---

## References

"""
            for i, result in enumerate(results, 1):
                ekm_content += f"{i}. [{result['title']}]({result['url']})\n"
            
            # Save
            filename = f"ekm_{topic.replace(' ', '_')[:50]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            output_file = RAW_OUTPUT / filename
            output_file.write_text(ekm_content, encoding='utf-8')
            
            return str(output_file)
            
        except Exception as e:
            print(f"  ❌ Error: {e}")
            return None
        finally:
            if instance:
                self.return_instance(instance)
    
    def harvest_batch_parallel(self, topics: List[tuple]) -> int:
        """Harvest batch in parallel across all instances"""
        success_count = 0
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self.harvest_topic, topic, cat): (topic, cat) 
                      for topic, cat in topics}
            
            for future in concurrent.futures.as_completed(futures):
                topic, cat = futures[future]
                try:
                    result = future.result(timeout=120)
                    if result:
                        with self.stats_lock:
                            success_count += 1
                            self.harvested_this_session += 1
                        print(f"  ✅ {cat}: {topic[:60]}")
                    else:
                        print(f"  ⚠️ {cat}: {topic[:60]}")
                except Exception as e:
                    print(f"  ❌ {cat}: {topic[:60]} - {e}")
        
        return success_count
    
    def organize_batch(self):
        """Run organizer"""
        print("\n" + "=" * 80)
        print("🔄 ORGANIZING...")
        print("=" * 80)
        try:
            result = subprocess.run(
                [str(PYTHON), str(ORGANIZER_SCRIPT)],
                capture_output=True,
                text=True,
                timeout=120
            )
            print(result.stdout)
            return True
        except Exception as e:
            print(f"❌ {e}")
            return False
    
    def run_swarm(self, batch_size=30, organize_every=30):
        """Run multi-GPU swarm harvesting"""
        print("\n" + "=" * 80)
        print("🚀 MULTI-GPU SWARM HARVESTER - QWEN2.5-CODER-32B-AWQ")
        print("=" * 80)
        print(f"Target: {self.target_ekms:,} EKMs")
        print(f"Batch: {batch_size} topics")
        print(f"Workers: {self.max_workers} parallel")
        print(f"Instances: {len(self.instances_ready)}")
        print(f"Authority: 11.0")
        print("=" * 80)
        
        # Organize pending
        raw_count = self.count_raw_ekms()
        if raw_count > 0:
            print(f"\n⚠️ {raw_count} raw EKMs pending - organizing...")
            self.organize_batch()
        
        iteration = 0
        
        while True:
            iteration += 1
            self.organized_count = self.count_organized_ekms()
            
            if self.organized_count >= self.target_ekms:
                print(f"\n🎯 TARGET REACHED: {self.organized_count:,} EKMs!")
                break
            
            print(f"\n{'='*80}")
            print(f"ITERATION {iteration}")
            print(f"Progress: {self.organized_count:,} / {self.target_ekms:,}")
            print(f"Remaining: {self.target_ekms - self.organized_count:,}")
            print(f"{'='*80}\n")
            
            # Generate topics
            topics = []
            for _ in range(batch_size):
                category = random.choice(list(SUBJECT_CATEGORIES.keys()))
                keyword = random.choice(SUBJECT_CATEGORIES[category])
                topic = self.generate_topic(category, keyword)
                topics.append((topic, category))
            
            # Harvest
            start = time.time()
            success = self.harvest_batch_parallel(topics)
            elapsed = time.time() - start
            
            print(f"\n✅ {success}/{batch_size} in {elapsed:.1f}s ({success/elapsed:.2f} EKMs/sec)")
            
            # Organize
            raw_count = self.count_raw_ekms()
            if self.harvested_this_session >= organize_every or raw_count >= organize_every:
                print(f"\n🔄 Organizing ({raw_count} raw)...")
                self.organize_batch()
                self.harvested_this_session = 0
                self.organized_count = self.count_organized_ekms()
                print(f"📊 Total: {self.organized_count:,} / {self.target_ekms:,}")
        
        print("\n✅ MISSION COMPLETE!")


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--target', type=int, default=10000)
    parser.add_argument('--batch', type=int, default=30)
    parser.add_argument('--workers', type=int, default=12)
    parser.add_argument('--organize-every', type=int, default=30)
    args = parser.parse_args()
    
    harvester = SwarmHarvester(target_ekms=args.target, max_workers=args.workers)
    harvester.run_swarm(batch_size=args.batch, organize_every=args.organize_every)


if __name__ == "__main__":
    main()
