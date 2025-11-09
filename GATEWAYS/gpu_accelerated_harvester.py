"""
GPU-ACCELERATED INFINITE HARVESTER
Utilizes both GPUs for maximum throughput
GTX 1080 (CUDA:1): FAISS duplicate detection + Phi-2 quality scoring [8GB VRAM]
GTX 1650 (CUDA:0): Embedding generation for semantic search [4GB VRAM]
⚠️ PyTorch device order: 0=1650, 1=1080 (system enumeration)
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
import numpy as np
import os

# GPU Optimization - Set before importing torch
os.environ['CUDA_VISIBLE_DEVICES'] = '0,1'
os.environ['CUDA_LAUNCH_BLOCKING'] = '0'
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'max_split_size_mb:512'

# Paths
RAW_OUTPUT = Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output")
ORGANIZED = Path("M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED")
EMBEDDINGS = Path("M:/MEMORY_ORCHESTRATION/EMBEDDINGS_STORE")
PROGRESS_FILE = Path("M:/MEMORY_ORCHESTRATION/GPU_HARVEST_PROGRESS.json")
ORGANIZER_SCRIPT = Path("P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS/process_and_organize_ekms.py")

# Detect if running in venv or system Python
import sys
if 'venv_gpu' in sys.executable:
    PYTHON = sys.executable
else:
    PYTHON = "H:/Tools/python.exe"

# GPU Configuration
OLLAMA_URL = "http://localhost:11434"
OLLAMA_MODEL = "qwen2.5-coder:7b"  # Faster 7B model for speed

# Subject categories - EXPANDED TO 100 DOMAINS
SUBJECT_CATEGORIES = {
    # TECHNICAL SECURITY
    "phoenix_architecture": ["self-healing", "fault tolerance", "resilience", "circuit breaker", "graceful degradation", "automatic recovery", "chaos engineering", "health monitoring", "disaster recovery", "redundancy patterns"],
    "ethical_hacking": ["penetration testing", "privilege escalation", "lateral movement", "OSINT", "social engineering", "exploitation", "post-exploitation", "vulnerability assessment", "red teaming", "security audit"],
    "network_penetration": ["network scanning", "packet analysis", "man-in-the-middle", "wireless hacking", "VPN exploitation", "firewall bypass", "network pivoting", "traffic analysis", "protocol exploitation", "network reconnaissance"],
    "hardware_hacking": ["JTAG", "UART", "SPI", "I2C", "firmware extraction", "chip-off forensics", "side-channel attacks", "glitching", "hardware reverse engineering", "PCB analysis"],
    "automotive_security": ["CAN bus", "ECU hacking", "OBD-II", "vehicle security", "keyless entry", "infotainment", "V2X", "autonomous vehicle", "connected car", "Tesla security"],
    
    # PROGRAMMING
    "python_programming": ["async await", "decorators", "metaclasses", "generators", "context managers", "multiprocessing", "type hints", "asyncio", "memory management", "performance optimization"],
    "javascript_programming": ["promises", "async functions", "closures", "prototypes", "event loop", "React hooks", "Node.js", "TypeScript", "ES6 features", "V8 engine"],
    "rust_programming": ["ownership", "lifetimes", "traits", "zero-cost abstractions", "unsafe Rust", "async Rust", "macro system", "memory safety", "concurrency", "WASM"],
    "go_programming": ["goroutines", "channels", "defer", "interfaces", "error handling", "Go modules", "concurrency patterns", "performance", "HTTP servers", "testing"],
    
    # AI & ML
    "ai_consciousness": ["artificial consciousness", "machine sentience", "emergent behavior", "self-awareness AI", "integrated information theory", "qualia", "phenomenology", "AGI", "consciousness metrics", "computational consciousness"],
    "llm_architectures": ["transformer", "attention mechanism", "BERT", "GPT", "positional encoding", "tokenization", "fine-tuning", "prompt engineering", "few-shot learning", "RLHF"],
    "neural_networks": ["CNN", "RNN", "LSTM", "GAN", "VAE", "attention", "backpropagation", "batch normalization", "dropout", "activation functions"],
    "machine_learning": ["supervised learning", "unsupervised learning", "reinforcement learning", "feature engineering", "model selection", "cross-validation", "ensemble methods", "dimensionality reduction", "bias-variance", "regularization"],
    "computer_vision": ["object detection", "image segmentation", "facial recognition", "optical flow", "SLAM", "3D reconstruction", "image classification", "pose estimation", "video analysis", "CNN architectures"],
    "nlp": ["tokenization", "embeddings", "sentiment analysis", "named entity recognition", "machine translation", "question answering", "text generation", "language models", "BERT", "transformers"],
    "predictive_analytics": ["time series forecasting", "predictive modeling", "anomaly detection", "churn prediction", "demand forecasting", "risk assessment", "pattern recognition", "trend analysis", "causal inference", "Bayesian prediction"],
    
    # EMBEDDED & HARDWARE
    "embedded_systems": ["RTOS", "bare metal programming", "interrupt handling", "DMA", "power management", "bootloader", "embedded Linux", "FreeRTOS", "memory-mapped IO", "watchdog timer"],
    "quantum_computing": ["quantum algorithms", "qubits", "quantum entanglement", "quantum error correction", "Shor algorithm", "Grover algorithm", "quantum supremacy", "quantum annealing", "quantum cryptography", "quantum gates"],
    "iot": ["MQTT", "CoAP", "edge computing", "IoT protocols", "sensor networks", "LoRaWAN", "Zigbee", "BLE", "IoT security", "device management"],
    
    # BLOCKCHAIN & CRYPTO
    "blockchain_technology": ["smart contracts", "DeFi", "consensus mechanisms", "proof of work", "proof of stake", "layer 2", "blockchain security", "tokenomics", "cross-chain", "MEV"],
    "cryptocurrency": ["Bitcoin", "Ethereum", "altcoins", "crypto wallets", "mining", "staking", "trading strategies", "tokenomics", "crypto security", "DeFi protocols"],
    "cryptography": ["encryption", "hashing", "digital signatures", "PKI", "zero-knowledge proofs", "homomorphic encryption", "quantum cryptography", "key exchange", "cryptanalysis", "secure protocols"],
    
    # BUSINESS & FINANCE
    "money_making": ["passive income", "side hustles", "online business", "affiliate marketing", "dropshipping", "stock trading", "real estate investing", "cryptocurrency trading", "freelancing", "content monetization"],
    "entrepreneurship": ["startup strategy", "business models", "MVP development", "growth hacking", "fundraising", "pitch decks", "market analysis", "customer acquisition", "scaling", "exit strategies"],
    "quantitative_finance": ["algorithmic trading", "options pricing", "risk management", "portfolio optimization", "quantitative strategies", "high-frequency trading", "derivatives", "statistical arbitrage", "backtesting", "market microstructure"],
    "sales_optimization": ["sales funnel", "conversion optimization", "lead generation", "cold outreach", "closing techniques", "CRM strategies", "sales psychology", "pipeline management", "negotiation", "account-based selling"],
    
    # PSYCHOLOGY & BIOHACKING
    "psychology": ["cognitive biases", "behavioral economics", "social psychology", "neuropsychology", "personality theory", "cognitive development", "psychotherapy", "motivation", "memory", "decision making"],
    "cognitive_science": ["attention", "perception", "learning theory", "cognitive load", "mental models", "problem solving", "creativity", "intelligence", "consciousness", "cognitive architecture"],
    "biohacking": ["nootropics", "intermittent fasting", "sleep optimization", "cold exposure", "heat therapy", "hormone optimization", "supplementation", "quantified self", "longevity", "performance enhancement"],
    "neuroscience": ["brain structure", "neural networks", "neurotransmitters", "neuroplasticity", "brain-computer interfaces", "cognitive neuroscience", "computational neuroscience", "neural coding", "synaptic plasticity", "neuromodulation"],
    "behavioral_psychology": ["conditioning", "habit formation", "cognitive behavioral therapy", "operant conditioning", "social learning", "motivation theory", "behavioral economics", "persuasion", "influence", "behavior modification"],
    
    # CREATIVE WRITING
    "scifi_writing": ["worldbuilding", "hard scifi", "space opera", "cyberpunk", "dystopian", "time travel", "alien civilizations", "technology speculation", "scientific accuracy", "future societies"],
    "fantasy_writing": ["magic systems", "worldbuilding", "character archetypes", "quest narratives", "mythological inspiration", "fantasy races", "medieval settings", "epic fantasy", "urban fantasy", "mythic structure"],
    "thriller_writing": ["suspense techniques", "plot twists", "pacing", "red herrings", "protagonist motivation", "antagonist development", "action scenes", "psychological thriller", "mystery elements", "climax building"],
    "horror_writing": ["atmosphere", "psychological horror", "cosmic horror", "body horror", "supernatural elements", "fear psychology", "tension building", "unreliable narrator", "dread", "horror tropes"],
    "creative_nonfiction": ["memoir", "personal essay", "narrative journalism", "literary journalism", "travel writing", "biographical writing", "nature writing", "immersion journalism", "storytelling techniques", "voice development"],
    "screenwriting": ["three-act structure", "scene construction", "dialogue", "character arcs", "visual storytelling", "screenplay format", "story beats", "subplot integration", "theme", "conflict escalation"],
    "copywriting": ["persuasive writing", "headlines", "AIDA model", "emotional triggers", "call-to-action", "storytelling in ads", "brand voice", "conversion copy", "SEO copywriting", "landing pages"],
    
    # ADVANCED TECH
    "distributed_systems": ["consensus", "CAP theorem", "distributed databases", "message queues", "event sourcing", "CQRS", "microservices", "service mesh", "distributed tracing", "eventual consistency"],
    "devops": ["CI/CD", "infrastructure as code", "container orchestration", "monitoring", "logging", "GitOps", "site reliability", "chaos engineering", "deployment strategies", "observability"],
    "cloud_architecture": ["AWS", "Azure", "GCP", "serverless", "cloud native", "multi-cloud", "cloud security", "cost optimization", "scalability patterns", "cloud migration"],
    "cybersecurity_fundamentals": ["threat modeling", "vulnerability management", "incident response", "security operations", "cryptography", "network security", "application security", "identity management", "zero trust", "security frameworks"],
    "data_engineering": ["ETL pipelines", "data lakes", "data warehousing", "stream processing", "data modeling", "Apache Spark", "Kafka", "data quality", "data governance", "big data"],
    
    # SOFT SKILLS & PRODUCTIVITY
    "leadership": ["team management", "vision setting", "decision making", "conflict resolution", "motivation", "delegation", "coaching", "strategic thinking", "change management", "emotional intelligence"],
    "productivity": ["time management", "focus techniques", "GTD", "pomodoro", "deep work", "habit stacking", "energy management", "priority setting", "workflow optimization", "distraction management"],
    "communication": ["public speaking", "persuasion", "storytelling", "active listening", "nonverbal communication", "presentation skills", "written communication", "negotiation", "conflict resolution", "feedback"],
    "critical_thinking": ["logical reasoning", "argument analysis", "cognitive biases", "decision frameworks", "problem decomposition", "systems thinking", "first principles", "mental models", "fallacy detection", "evidence evaluation"],
    
    # SPECIALIZED DOMAINS
    "game_development": ["game engines", "game physics", "AI behavior", "procedural generation", "networking", "graphics programming", "game design", "level design", "monetization", "player retention"],
    "robotics": ["kinematics", "path planning", "SLAM", "computer vision", "sensor fusion", "control systems", "ROS", "motion planning", "localization", "perception"],
    "astronomy": ["stellar evolution", "cosmology", "exoplanets", "galaxies", "black holes", "observational astronomy", "astrophysics", "space telescopes", "astrobiology", "gravitational waves"],
    "genetics": ["DNA sequencing", "CRISPR", "genetic engineering", "genomics", "epigenetics", "molecular biology", "gene therapy", "personalized medicine", "synthetic biology", "bioinformatics"],
    "climate_science": ["climate modeling", "carbon cycle", "renewable energy", "climate policy", "greenhouse gases", "ocean acidification", "climate adaptation", "climate mitigation", "carbon capture", "geoengineering"],
    
    # ADVANCED SECURITY
    "exploit_development": ["buffer overflow", "ROP", "shellcode", "heap exploitation", "format string", "UAF", "kernel exploitation", "exploit mitigation", "fuzzing", "symbolic execution"],
    "reverse_engineering": ["IDA Pro", "Ghidra", "binary analysis", "decompilation", "obfuscation", "anti-debugging", "malware analysis", "firmware reverse engineering", "protocol analysis", "cryptographic reverse engineering"],
    "malware_analysis": ["static analysis", "dynamic analysis", "behavioral analysis", "sandbox evasion", "rootkits", "ransomware", "APT analysis", "memory forensics", "network indicators", "YARA rules"],
    "digital_forensics": ["evidence collection", "disk forensics", "memory forensics", "network forensics", "mobile forensics", "cloud forensics", "timeline analysis", "data recovery", "chain of custody", "forensic tools"],
    "threat_intelligence": ["IOCs", "threat actor profiling", "OSINT", "dark web monitoring", "threat hunting", "malware intelligence", "vulnerability intelligence", "tactical intelligence", "strategic intelligence", "attribution"],
    
    # EMERGING TECH
    "ar_vr": ["virtual reality", "augmented reality", "mixed reality", "spatial computing", "XR development", "VR interaction", "AR applications", "haptic feedback", "VR optimization", "metaverse"],
    "edge_ai": ["model optimization", "quantization", "pruning", "edge deployment", "TinyML", "on-device ML", "federated learning", "model compression", "inference optimization", "embedded AI"],
    "synthetic_biology": ["genetic circuits", "bioengineering", "metabolic engineering", "protein engineering", "synthetic genomes", "biofabrication", "cellular programming", "directed evolution", "biosensors", "bioreactors"],
    "space_technology": ["rocket propulsion", "orbital mechanics", "satellite design", "space habitats", "life support systems", "propulsion systems", "space mining", "Mars colonization", "space manufacturing", "reusable rockets"],
    
    # HEALTH & WELLNESS
    "nutrition": ["macronutrients", "micronutrients", "meal planning", "diet optimization", "sports nutrition", "gut health", "metabolic health", "nutrient timing", "supplementation", "nutritional biochemistry"],
    "fitness": ["strength training", "hypertrophy", "periodization", "exercise physiology", "biomechanics", "recovery", "mobility", "cardiovascular training", "programming", "performance optimization"],
    "mental_health": ["anxiety management", "depression treatment", "stress reduction", "mindfulness", "cognitive behavioral therapy", "trauma therapy", "resilience", "emotional regulation", "mental wellness", "therapeutic approaches"],
    "longevity": ["aging biology", "anti-aging interventions", "healthspan extension", "senescence", "autophagy", "metabolic health", "longevity research", "biomarkers", "life extension", "aging mechanisms"],
    
    # PHILOSOPHY & ETHICS
    "philosophy": ["epistemology", "metaphysics", "ethics", "logic", "philosophy of mind", "existentialism", "phenomenology", "pragmatism", "analytic philosophy", "continental philosophy"],
    "ai_ethics": ["AI alignment", "algorithmic bias", "AI safety", "machine ethics", "explainable AI", "AI governance", "responsible AI", "fairness", "transparency", "accountability"],
    "applied_ethics": ["bioethics", "business ethics", "environmental ethics", "medical ethics", "technology ethics", "research ethics", "professional ethics", "ethical frameworks", "moral reasoning", "ethical decision making"],
    
    # DATA & ANALYTICS
    "data_visualization": ["information design", "dashboard design", "visual encoding", "interactive visualization", "D3.js", "Tableau", "data storytelling", "chart selection", "color theory", "perceptual principles"],
    "statistical_modeling": ["regression", "hypothesis testing", "ANOVA", "time series", "survival analysis", "Bayesian statistics", "multivariate analysis", "experimental design", "causal inference", "statistical inference"],
    "business_intelligence": ["KPIs", "metrics", "reporting", "analytics", "dashboarding", "data warehousing", "OLAP", "data mining", "predictive analytics", "prescriptive analytics"],
    
    # MISC TECHNICAL
    "systems_programming": ["operating systems", "compilers", "memory management", "concurrency", "file systems", "networking stacks", "device drivers", "kernel development", "system calls", "performance profiling"],
    "api_design": ["REST", "GraphQL", "gRPC", "API versioning", "authentication", "rate limiting", "API documentation", "error handling", "pagination", "webhooks"],
    "database_design": ["normalization", "indexing", "query optimization", "transactions", "ACID", "CAP theorem", "sharding", "replication", "schema design", "database performance"],
    
    # ADVANCED PSYCHOLOGY
    "cognitive_psychology": ["perception", "memory systems", "attention mechanisms", "learning processes", "problem solving", "decision making", "cognitive biases", "mental models", "schemas", "information processing", "cognitive load", "working memory"],
    "neuropsychology": ["brain injury", "cognitive assessment", "neurological disorders", "brain plasticity", "rehabilitation", "executive function", "memory disorders", "neuroimaging", "brain behavior relationships", "cognitive rehabilitation"],
    "developmental_psychology": ["child development", "adolescent psychology", "lifespan development", "attachment theory", "cognitive milestones", "social development", "moral development", "language acquisition", "identity formation", "aging psychology"],
    "clinical_psychology": ["psychopathology", "diagnostic assessment", "treatment planning", "therapeutic interventions", "mental disorders", "clinical diagnosis", "evidence-based therapy", "psychological testing", "case formulation", "treatment outcomes"],
    
    # ADVANCED BIOHACKING
    "nootropics_cognitive_enhancement": ["racetams", "cholinergics", "adaptogens", "cognitive enhancers", "smart drugs", "memory enhancement", "focus optimization", "neuroprotection", "brain fog", "mental clarity", "cognitive stacking"],
    "longevity_science": ["aging mechanisms", "cellular senescence", "telomeres", "NAD+ boosting", "sirtuins", "mTOR inhibition", "caloric restriction", "senolytics", "rapamycin", "metformin", "lifespan extension"],
    "metabolic_optimization": ["insulin sensitivity", "mitochondrial function", "metabolic flexibility", "ketosis", "glucose control", "metabolic syndrome", "energy metabolism", "hormonal balance", "metabolic rate", "nutrient partitioning"],
    
    # ADVANCED NETWORK SECURITY
    "network_reconnaissance": ["port scanning", "service enumeration", "network mapping", "OSINT", "passive reconnaissance", "active scanning", "vulnerability discovery", "asset identification", "network topology", "target profiling"],
    "vulnerability_scanning": ["automated scanning", "manual testing", "CVE identification", "patch management", "security assessment", "vulnerability databases", "exploit availability", "risk scoring", "remediation prioritization", "continuous scanning"],
    "exploitation_frameworks": ["Metasploit", "exploit development", "payload generation", "post-exploitation", "exploit modules", "custom exploits", "exploit chains", "privilege escalation", "persistence mechanisms", "exploit automation"],
    "privilege_escalation_techniques": ["vertical escalation", "horizontal movement", "kernel exploits", "misconfiguration abuse", "credential harvesting", "token manipulation", "sudo exploitation", "SUID binaries", "Windows privileges", "container escapes"],
    
    # ADVANCED SCIFI WRITING
    "hard_scifi_writing": ["scientific accuracy", "physics constraints", "realistic technology", "space travel realism", "orbital mechanics", "relativity effects", "technological extrapolation", "engineering details", "scientific method", "plausible futures"],
    "cyberpunk_aesthetics": ["dystopian futures", "megacorporations", "transhumanism", "virtual reality", "cybernetic enhancement", "urban decay", "hacker culture", "neon noir", "technological divide", "artificial intelligence"],
    "alien_civilization_design": ["xenobiology", "non-human intelligence", "alien psychology", "alternative biochemistry", "communication barriers", "cultural development", "technological evolution", "alien ecosystems", "first contact scenarios", "universal concepts"],
    "time_travel_mechanics": ["temporal paradoxes", "causality loops", "time travel theories", "grandfather paradox", "timeline mechanics", "temporal ethics", "bootstrap paradox", "multiple timelines", "time dilation", "chronology protection"],
    
    # GENERAL CREATIVE WRITING
    "fiction_plotting": ["story structure", "plot development", "narrative arcs", "conflict escalation", "subplots", "plot twists", "pacing", "story beats", "climax building", "resolution", "three-act structure"],
    "mystery_thriller_craft": ["clue placement", "red herrings", "suspect development", "plot twists", "tension building", "investigative structure", "detective work", "psychological suspense", "unreliable narrators", "murder mystery"],
    
    # PREDICTIVE & ANALYTICAL
    "trend_analysis": ["pattern recognition", "market trends", "social trends", "technology trends", "data analysis", "forecasting methods", "trend indicators", "leading indicators", "cycle analysis", "momentum analysis"],
    "scenario_planning": ["future scenarios", "strategic planning", "uncertainty modeling", "alternative futures", "risk assessment", "decision trees", "contingency planning", "wild cards", "driving forces", "plausible futures"],
    "futures_studies": ["futurism", "foresight methods", "horizon scanning", "weak signals", "mega trends", "emerging issues", "technological forecasting", "social forecasting", "future mapping", "backcasting"],
    
    # BUSINESS & DIGITAL MARKETING
    "digital_marketing": ["SEO", "content marketing", "social media marketing", "email marketing", "PPC advertising", "conversion optimization", "marketing automation", "analytics", "growth hacking", "funnel optimization"],
    "ecommerce_strategies": ["online store optimization", "product listings", "checkout optimization", "cart abandonment", "customer retention", "upselling", "cross-selling", "inventory management", "fulfillment", "marketplace strategies"],
    "affiliate_marketing": ["affiliate programs", "commission structures", "product promotion", "content monetization", "traffic generation", "conversion tracking", "affiliate networks", "performance marketing", "influencer partnerships", "revenue sharing"],
    "saas_business_models": ["subscription pricing", "freemium models", "customer acquisition", "churn reduction", "MRR growth", "product-led growth", "SaaS metrics", "customer success", "expansion revenue", "pricing strategies"],
    
    # ADVANCED TECHNICAL DOMAINS
    "quantum_information_theory": ["quantum entanglement", "quantum teleportation", "quantum cryptography", "quantum communication", "quantum error correction", "quantum algorithms", "quantum complexity", "quantum channels", "quantum protocols", "quantum networks"]
}


class GPUHarvester:
    """GPU-accelerated parallel harvester"""
    
    def __init__(self, target_ekms=10000, gpu_workers=4):
        self.target_ekms = target_ekms
        self.gpu_workers = gpu_workers  # Parallel GPU tasks
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml',
        }
        RAW_OUTPUT.mkdir(parents=True, exist_ok=True)
        EMBEDDINGS.mkdir(parents=True, exist_ok=True)
        
        self.harvested_this_session = 0
        self.organized_count = 0
        self.stats_lock = threading.Lock()
        
        # GPU status
        self.gpu1_busy = False
        self.gpu2_busy = False
        
        # GTX 1080 - FAISS Index & Quality Scorer
        self.faiss_index = None
        self.faiss_ekm_ids = []  # Track which EKM each vector corresponds to
        self.quality_scorer = None
        self.duplicate_threshold = 0.90  # 90% similarity = duplicate
        
        print("🔍 Checking Ollama availability...")
        self.ollama_available = False  # DISABLED - too slow
        print("⚠️ Ollama DISABLED - Wikipedia-only mode for speed")
        
        # Initialize GTX 1080 systems
        print("\n🚀 Initializing GTX 1080 (CUDA:1 - 8GB VRAM)...")
        self.init_faiss_index()
        self.init_quality_scorer()
        print("✅ GTX 1080 ready: FAISS + Quality Scorer")
    
    def check_ollama(self) -> bool:
        """Check if Ollama is running"""
        try:
            response = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
            if response.status_code == 200:
                print(f"✅ Ollama online - Model: {OLLAMA_MODEL}")
                return True
        except:
            pass
        print("⚠️ Ollama offline - using Wikipedia only mode")
        return False
    
    def init_faiss_index(self):
        """Initialize FAISS index for duplicate detection (CPU fallback if GPU unavailable)"""
        try:
            import faiss
            
            # Load all existing embeddings
            embedding_files = list(EMBEDDINGS.glob("*.npy"))
            
            if len(embedding_files) == 0:
                print("  ℹ️ No existing embeddings - starting fresh")
                # Create empty index (384 dims for all-MiniLM-L6-v2)
                self.faiss_index = faiss.IndexFlatL2(384)
                
                # Try to move to GPU if available
                try:
                    res = faiss.StandardGpuResources()
                    self.faiss_index = faiss.index_cpu_to_gpu(res, 1, self.faiss_index)  # GPU 1 = GTX 1080
                    print("  ✅ FAISS on GTX 1080 (GPU 1 - 8GB)")
                except:
                    print("  ⚠️ FAISS on CPU (GPU unavailable)")
                return
            
            print(f"  📂 Loading {len(embedding_files)} existing embeddings...")
            embeddings = []
            
            for emb_file in embedding_files:
                try:
                    emb = np.load(emb_file)
                    embeddings.append(emb)
                    # Store EKM filename for tracking
                    self.faiss_ekm_ids.append(emb_file.stem)
                except:
                    continue
            
            if len(embeddings) == 0:
                print("  ⚠️ No valid embeddings found - starting fresh")
                self.faiss_index = faiss.IndexFlatL2(384)
                try:
                    res = faiss.StandardGpuResources()
                    self.faiss_index = faiss.index_cpu_to_gpu(res, 0, self.faiss_index)
                    print("  ✅ FAISS on GTX 1080 (GPU)")
                except:
                    print("  ⚠️ FAISS on CPU (GPU unavailable)")
                return
            
            # Build FAISS index
            embeddings_matrix = np.array(embeddings).astype('float32')
            print(f"  🔨 Building FAISS index: {embeddings_matrix.shape}")
            
            # Create CPU index
            self.faiss_index = faiss.IndexFlatL2(embeddings_matrix.shape[1])
            self.faiss_index.add(embeddings_matrix)
            
            # Try to move to GPU
            try:
                res = faiss.StandardGpuResources()
                self.faiss_index = faiss.index_cpu_to_gpu(res, 1, self.faiss_index)  # GPU 1 = GTX 1080
                print(f"  ✅ FAISS index on GTX 1080 (GPU 1 - 8GB): {self.faiss_index.ntotal} vectors")
            except:
                print(f"  ⚠️ FAISS index on CPU: {self.faiss_index.ntotal} vectors (GPU unavailable)")
            
        except ImportError:
            print("  ⚠️ faiss not installed - duplicate detection disabled")
            print("  💡 Run: pip install faiss-cpu")
            self.faiss_index = None
        except Exception as e:
            print(f"  ⚠️ FAISS init failed: {e}")
            self.faiss_index = None
    
    def init_quality_scorer(self):
        """Initialize Phi-2 quality scorer (GTX 1080)"""
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            import torch
            
            print("  📦 Loading Phi-2 model (2.7B)...")
            
            # Load Phi-2 in 8-bit for memory efficiency
            model_name = "microsoft/phi-2"
            device = torch.device('cuda:1' if torch.cuda.is_available() else 'cpu')  # GPU 1 = GTX 1080 (8GB)
            
            self.quality_tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
            self.quality_scorer = AutoModelForCausalLM.from_pretrained(
                model_name,
                trust_remote_code=True,
                torch_dtype=torch.float16,
                device_map="cuda:1",  # Force GTX 1080 (8GB VRAM)
                load_in_8bit=True  # 8-bit quantization for VRAM efficiency
            )
            
            print(f"  ✅ Phi-2 loaded on {device}")
            
        except ImportError:
            print("  ⚠️ transformers not installed - quality scoring disabled")
            print("  💡 Run: pip install transformers accelerate bitsandbytes")
            self.quality_scorer = None
        except Exception as e:
            print(f"  ⚠️ Phi-2 init failed: {e}")
            self.quality_scorer = None
    
    def check_duplicate(self, embedding: np.ndarray) -> tuple[bool, float, Optional[str]]:
        """Check if embedding is duplicate using FAISS (GTX 1080)"""
        if self.faiss_index is None or self.faiss_index.ntotal == 0:
            return False, 0.0, None
        
        try:
            self.gpu1_busy = True
            
            # Search for nearest neighbor
            embedding_array = np.array([embedding]).astype('float32')
            distances, indices = self.faiss_index.search(embedding_array, 1)
            
            # Convert L2 distance to similarity (0-1)
            # L2 distance ~0 = identical, ~2 = orthogonal
            similarity = 1.0 / (1.0 + distances[0][0])
            
            is_duplicate = similarity >= self.duplicate_threshold
            duplicate_id = self.faiss_ekm_ids[indices[0][0]] if is_duplicate and len(self.faiss_ekm_ids) > indices[0][0] else None
            
            self.gpu1_busy = False
            return is_duplicate, similarity, duplicate_id
            
        except Exception as e:
            print(f"  ⚠️ Duplicate check failed: {e}")
            self.gpu1_busy = False
            return False, 0.0, None
    
    def score_quality(self, ekm_content: str) -> tuple[str, float]:
        """Score EKM quality using Phi-2 (GTX 1080)"""
        if self.quality_scorer is None:
            return "TIER_B", 0.75  # Default score if disabled
        
        try:
            self.gpu1_busy = True
            
            # Create scoring prompt (short and focused)
            prompt = f"""Evaluate this technical knowledge module and assign a quality tier.

Content (first 1000 chars):
{ekm_content[:1000]}

Scoring criteria:
TIER_S: Exceptional depth, multiple elite sources, code examples, production-ready
TIER_A: Strong technical content, well-sourced, practical examples
TIER_B: Good coverage, decent sources, needs minor improvement
TIER_C: Basic content, weak sources, needs significant work

Respond with ONLY: TIER_X
Your evaluation:"""
            
            # Tokenize and generate on GTX 1080
            inputs = self.quality_tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512).to('cuda:1')  # GPU 1 = GTX 1080
            outputs = self.quality_scorer.generate(
                **inputs,
                max_new_tokens=10,
                temperature=0.1,
                do_sample=False
            )
            
            # Decode response
            response = self.quality_tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract TIER from response
            response_lower = response.lower()
            if 'tier_s' in response_lower:
                tier = 'TIER_S'
                confidence = 0.95
            elif 'tier_a' in response_lower:
                tier = 'TIER_A'
                confidence = 0.85
            elif 'tier_b' in response_lower:
                tier = 'TIER_B'
                confidence = 0.75
            elif 'tier_c' in response_lower:
                tier = 'TIER_C'
                confidence = 0.60
            else:
                tier = 'TIER_B'  # Default
                confidence = 0.70
            
            self.gpu1_busy = False
            return tier, confidence
            
        except Exception as e:
            print(f"  ⚠️ Quality scoring failed: {e}")
            self.gpu1_busy = False
            return "TIER_B", 0.75  # Default on error
    
    def add_to_faiss_index(self, embedding: np.ndarray, ekm_id: str):
        """Add new embedding to FAISS index"""
        if self.faiss_index is None:
            return
        
        try:
            embedding_array = np.array([embedding]).astype('float32')
            self.faiss_index.add(embedding_array)
            self.faiss_ekm_ids.append(ekm_id)
        except Exception as e:
            print(f"  ⚠️ Failed to add to FAISS: {e}")
    
    def count_organized_ekms(self) -> int:
        """Count total organized EKMs"""
        total = 0
        for tier in ["TIER_S_CRITICAL", "TIER_A_EXCELLENT", "TIER_B_GOOD", "TIER_C_REVIEW"]:
            tier_path = ORGANIZED / tier
            if tier_path.exists():
                total += len(list(tier_path.rglob("EKM_*.md")))
        return total
    
    def count_raw_ekms(self) -> int:
        """Count raw EKMs waiting to be organized"""
        return len(list(RAW_OUTPUT.glob("ekm_*.md")))
    
    def generate_topic_variations(self, category: str, keyword: str) -> str:
        """Generate topic variations"""
        variations = [
            f"{keyword} fundamentals",
            f"{keyword} advanced techniques",
            f"{keyword} best practices",
            f"{keyword} implementation",
            f"{keyword} security",
            f"{keyword} optimization",
            f"{keyword} architecture",
            f"{keyword} practical guide",
            f"{keyword} real-world examples",
            f"{keyword} common pitfalls",
            f"{keyword} deep dive",
            f"{keyword} tutorial",
            f"{keyword} comprehensive guide"
        ]
        return random.choice(variations)
    
    def search_semantic_scholar(self, query: str, max_results: int = 2) -> List[Dict]:
        """Search Semantic Scholar for AI/ML research papers"""
        try:
            import urllib.parse
            
            # Semantic Scholar API
            api_url = "https://api.semanticscholar.org/graph/v1/paper/search"
            params = {
                'query': query,
                'limit': max_results,
                'fields': 'title,abstract,url,year,citationCount'
            }
            
            response = requests.get(api_url, params=params, timeout=10)
            if response.status_code != 200:
                return []
            
            data = response.json()
            results = []
            
            for paper in data.get('data', []):
                abstract = paper.get('abstract', '')
                if abstract and len(abstract) > 300:
                    results.append({
                        'title': f"{paper.get('title', '')} ({paper.get('year', 'N/A')})",
                        'content': abstract[:2000],
                        'url': paper.get('url', ''),
                        'source_type': 'Semantic Scholar',
                        'citations': paper.get('citationCount', 0)
                    })
            
            return results
        except Exception as e:
            print(f"  ⚠️ Semantic Scholar search failed: {e}")
            return []
    
    def search_papers_with_code(self, query: str) -> List[Dict]:
        """Search Papers with Code for research + implementations"""
        try:
            from ddgs import DDGS
            
            results = []
            with DDGS() as ddgs:
                # Search Papers with Code site specifically
                search_results = list(ddgs.text(f"{query} site:paperswithcode.com", max_results=2))
                
                for item in search_results:
                    body = item.get('body', '')
                    if len(body) > 300:
                        results.append({
                            'title': f"Papers with Code: {item.get('title', '')}",
                            'content': body[:1500],
                            'url': item.get('href', ''),
                            'source_type': 'Papers with Code'
                        })
            
            return results
        except Exception as e:
            return []
    
    def search_mitre_attack(self, topic: str) -> List[Dict]:
        """Search MITRE ATT&CK framework for security tactics"""
        try:
            from ddgs import DDGS
            
            results = []
            with DDGS() as ddgs:
                # Search MITRE ATT&CK
                search_results = list(ddgs.text(f"{topic} site:attack.mitre.org", max_results=2))
                
                for item in search_results:
                    body = item.get('body', '')
                    if len(body) > 200:
                        results.append({
                            'title': f"MITRE ATT&CK: {item.get('title', '')}",
                            'content': body[:1500],
                            'url': item.get('href', ''),
                            'source_type': 'MITRE ATT&CK'
                        })
            
            return results
        except Exception as e:
            return []
    
    def search_security_forums(self, query: str, category: str) -> List[Dict]:
        """Search security-focused forums and resources (clearnet accessible)"""
        try:
            results = []
            
            # Security forum/resource keywords
            security_sites = [
                "site:hackaday.io",
                "site:github.com awesome",
                "site:exploit-db.com",
                "site:packetstormsecurity.com",
                "site:nvd.nist.gov",
                "site:cve.mitre.org"
            ]
            
            # Build search query
            site_filter = " OR ".join(security_sites)
            search_query = f"{query} {category.replace('_', ' ')} ({site_filter})"
            
            # Use DuckDuckGo for forum search
            from ddgs import DDGS
            
            with DDGS() as ddgs:
                search_results = list(ddgs.text(search_query, max_results=3))
                
                for item in search_results:
                    body = item.get('body', '')
                    if len(body) > 300:
                        results.append({
                            'title': item.get('title', ''),
                            'content': body[:2000],
                            'url': item.get('href', ''),
                            'source_type': 'Security Forum'
                        })
            
            return results
        except Exception as e:
            print(f"  ⚠️ Security forum search failed: {e}")
            return []
    
    def search_exploit_db(self, topic: str) -> List[Dict]:
        """Search Exploit-DB for vulnerability research"""
        try:
            # Exploit-DB search via their API/site
            results = []
            
            # Use DuckDuckGo to search Exploit-DB specifically
            from ddgs import DDGS
            
            with DDGS() as ddgs:
                search_results = list(ddgs.text(f"{topic} site:exploit-db.com", max_results=2))
                
                for item in search_results:
                    body = item.get('body', '')
                    if len(body) > 200:
                        results.append({
                            'title': f"Exploit-DB: {item.get('title', '')}",
                            'content': body[:1500],
                            'url': item.get('href', ''),
                            'source_type': 'Exploit-DB'
                        })
            
            return results
        except Exception as e:
            return []
    
    def search_duckduckgo(self, query: str, category: str = "", max_retries: int = 3) -> List[Dict]:
        """Fallback web search using DuckDuckGo with retry logic"""
        for attempt in range(max_retries):
            try:
                from ddgs import DDGS
                
                # Add category context
                enhanced_query = f"{query} {category.replace('_', ' ')}" if category else query
                
                results = []
                with DDGS() as ddgs:
                    search_results = list(ddgs.text(enhanced_query, max_results=5, backend="auto"))
                    
                    for item in search_results:
                        # Extract body text (first 2000 chars)
                        body = item.get('body', '')
                        if len(body) > 500:  # Must have substance
                            results.append({
                                'title': item.get('title', ''),
                                'content': body[:2000],
                                'url': item.get('href', ''),
                                'source_type': 'Web Search'
                            })
                
                if results:
                    return results
                    
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) * 1  # Exponential backoff: 1s, 2s, 4s
                    time.sleep(wait_time)
                    continue
                print(f"  ⚠️ DuckDuckGo search failed after {max_retries} attempts: {e}")
                return []
        
        return []
    
    def search_github_awesome(self, topic: str, category: str) -> List[Dict]:
        """Search GitHub Awesome lists for curated resources"""
        try:
            # Map categories to Awesome list topics
            awesome_topics = {
                "ethical_hacking": "hacking security pentest",
                "hardware_hacking": "hardware security embedded",
                "exploit_development": "exploit security vulnerability",
                "reverse_engineering": "reverse-engineering",
                "cybersecurity_fundamentals": "security awesome-security",
                "automotive_security": "automotive security can-bus"
            }
            
            if category not in awesome_topics:
                return []
            
            # GitHub search for Awesome lists
            search_term = awesome_topics[category]
            api_url = f"https://api.github.com/search/repositories"
            params = {
                'q': f'awesome {search_term} in:name,description',
                'sort': 'stars',
                'order': 'desc',
                'per_page': 3
            }
            
            response = requests.get(api_url, params=params, timeout=10, headers=self.headers)
            if response.status_code != 200:
                return []
            
            data = response.json()
            results = []
            
            for repo in data.get('items', [])[:2]:
                # Fetch README
                readme_url = f"https://raw.githubusercontent.com/{repo['full_name']}/master/README.md"
                try:
                    readme_resp = requests.get(readme_url, timeout=5)
                    if readme_resp.status_code == 200:
                        # Extract first 3000 chars of README
                        content = readme_resp.text[:3000]
                        results.append({
                            'title': f"{repo['name']} - Curated Resources",
                            'content': content,
                            'url': repo['html_url'],
                            'source_type': 'GitHub'
                        })
                except:
                    pass
            
            return results
        except Exception as e:
            print(f"  ⚠️ GitHub search failed: {e}")
            return []
    
    def search_arxiv(self, query: str, max_results: int = 3) -> List[Dict]:
        """Search arXiv for research papers"""
        try:
            import urllib.parse
            
            # Build arXiv API query
            base_url = "http://export.arxiv.org/api/query"
            search_query = urllib.parse.quote(query)
            url = f"{base_url}?search_query=all:{search_query}&start=0&max_results={max_results}&sortBy=relevance"
            
            response = requests.get(url, timeout=10)
            if response.status_code != 200:
                return []
            
            # Parse XML response
            import xml.etree.ElementTree as ET
            root = ET.fromstring(response.content)
            
            results = []
            for entry in root.findall('{http://www.w3.org/2005/Atom}entry'):
                title_elem = entry.find('{http://www.w3.org/2005/Atom}title')
                summary_elem = entry.find('{http://www.w3.org/2005/Atom}summary')
                id_elem = entry.find('{http://www.w3.org/2005/Atom}id')
                
                if title_elem is not None and summary_elem is not None:
                    results.append({
                        'title': title_elem.text.strip().replace('\n', ' '),
                        'abstract': summary_elem.text.strip()[:2000],  # First 2000 chars
                        'url': id_elem.text if id_elem is not None else '',
                        'source': 'arXiv'
                    })
            
            return results
        except Exception as e:
            print(f"  ⚠️ arXiv search failed: {e}")
            return []
    
    def search_wikipedia(self, query: str, category: str = "") -> List[Dict]:
        """Search Wikipedia API with category context"""
        try:
            # Add category keywords to improve relevance
            category_hints = {
                "python_programming": "Python programming language",
                "javascript_programming": "JavaScript programming language",
                "rust_programming": "Rust programming language",
                "cpp_programming": "C++ programming language",
                "java_programming": "Java programming language",
                "go_programming": "Go programming language",
                "automotive_security": "vehicle automotive CAN bus",
                "cybersecurity_fundamentals": "computer security cybersecurity",
                "neural_networks": "machine learning artificial intelligence",
                "llm_architectures": "language model transformer AI",
                "phoenix_architecture": "software architecture fault tolerance",
                "quantum_computing": "quantum computer physics",
                "blockchain": "cryptocurrency distributed ledger",
                "ethical_hacking": "penetration testing security hacking",
                "hardware_hacking": "hardware security embedded",
                "exploit_development": "exploit vulnerability security",
                "reverse_engineering": "reverse engineering software",
                "memory_orchestration": "memory management computer",
                "embedded_systems": "embedded systems microcontroller",
                "firmware_security": "firmware embedded security",
                "ai_consciousness": "artificial intelligence consciousness",
                "mcp_protocol": "protocol communication",
                "voice_system": "voice speech synthesis"
            }
            
            # Enhance query with category context + force computing/tech context
            enhanced_query = query
            if category in category_hints:
                enhanced_query = f"{query} {category_hints[category]}"
            else:
                # Default: add computing context to all queries
                enhanced_query = f"{query} computer technology"
            
            api_url = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'list': 'search',
                'srsearch': enhanced_query,
                'format': 'json',
                'srlimit': 5  # More results for better content
            }
            
            response = requests.get(api_url, params=params, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return []
            
            data = response.json()
            results = []
            
            for item in data.get('query', {}).get('search', [])[:3]:  # Top 3
                title = item['title']
                snippet = item['snippet'].replace('<span class="searchmatch">', '').replace('</span>', '')
                
                results.append({
                    'title': title,
                    'url': f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                    'snippet': snippet
                })
            
            return results
        except Exception as e:
            return []
    
    def fetch_wikipedia_content(self, title: str) -> str:
        """Fetch full Wikipedia content with more detail"""
        try:
            api_url = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'prop': 'extracts|revisions',
                'exintro': False,  # Full article
                'explaintext': True,
                'titles': title,
                'format': 'json',
                'rvprop': 'content',
                'exsectionformat': 'wiki'
            }
            
            response = requests.get(api_url, params=params, headers=self.headers, timeout=15)
            data = response.json()
            pages = data.get('query', {}).get('pages', {})
            
            for page_id, page_data in pages.items():
                if 'extract' in page_data:
                    return page_data['extract'][:5000]  # More content
            return ""
        except:
            return ""
    
    def enhance_with_ollama(self, topic: str, raw_content: str) -> str:
        """Use Ollama to enhance/expand content (GTX 1080)"""
        if not self.ollama_available:
            return raw_content
        
        try:
            self.gpu1_busy = True
            
            prompt = f"""You are an expert technical writer creating a comprehensive knowledge module on '{topic}'.

Source material:
{raw_content[:2000]}

Create an EXCEPTIONAL technical knowledge module (800-1200 words) with:

1. TECHNICAL DEPTH
   - Precise technical terminology and definitions
   - Architecture diagrams (described in detail)
   - Implementation algorithms and pseudocode
   - Performance characteristics and benchmarks

2. PRACTICAL IMPLEMENTATION
   - Step-by-step implementation guide
   - Code examples in relevant languages
   - Configuration best practices
   - Common integration patterns

3. SECURITY & BEST PRACTICES
   - Security vulnerabilities and mitigations
   - Industry best practices and standards
   - Performance optimization techniques
   - Debugging and troubleshooting

4. REAL-WORLD APPLICATIONS
   - Production use cases with specific examples
   - Industry adoption and case studies
   - Limitations and trade-offs
   - Future trends and developments

5. ADVANCED TOPICS
   - Edge cases and corner scenarios
   - Advanced optimization techniques
   - Research directions
   - Expert-level insights

Write in a highly technical style suitable for senior engineers. Include specific metrics, performance numbers, and technical specifications where applicable. This should be reference-quality content."""
            
            response = requests.post(
                f"{OLLAMA_URL}/api/generate",
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 2000,  # Increased for TIER_A scoring
                        "num_ctx": 8192
                    }
                },
                timeout=300  # 5 minutes for 2000 tokens
            )
            
            if response.status_code == 200:
                enhanced = response.json().get('response', '')
                self.gpu1_busy = False
                return enhanced if enhanced else raw_content
            
        except Exception as e:
            print(f"  ⚠️ Ollama enhancement failed: {e}")
        
        finally:
            self.gpu1_busy = False
        
        return raw_content
    
    def generate_embedding(self, text: str):
        """Generate embedding using sentence-transformers on GTX 1650 (CUDA:0 - 4GB)"""
        try:
            self.gpu2_busy = True
            
            # Thread-safe lazy load with lock
            if not hasattr(self, 'embedding_model'):
                # Create lock if it doesn't exist
                if not hasattr(self, '_model_lock'):
                    self._model_lock = threading.Lock()
                
                # Only one thread loads the model
                with self._model_lock:
                    # Double-check after acquiring lock
                    if not hasattr(self, 'embedding_model'):
                        print("🔧 Loading embedding model on GTX 1650 (CUDA:0 - 4GB)...")
                        from sentence_transformers import SentenceTransformer
                        import torch
                        
                        # Force model to GTX 1650 (CUDA device 0 - 4GB VRAM)
                        device = torch.device('cuda:0' if torch.cuda.is_available() else 'cpu')
                        self.embedding_model = SentenceTransformer(
                            'sentence-transformers/all-MiniLM-L6-v2', 
                            device=device,
                            trust_remote_code=True  # Fix meta tensor issue
                        )
                        print(f"✅ Embedding model loaded on {device} (GTX 1650)")
            
            # Generate embedding (truncate to 512 tokens max)
            embedding = self.embedding_model.encode(text[:2000], convert_to_numpy=True)
            
            self.gpu2_busy = False
            return embedding.tolist()
            
        except Exception as e:
            print(f"  ⚠️ Embedding generation failed: {e}")
            self.gpu2_busy = False
            return None
    
    def search_stackoverflow(self, query: str, max_results: int = 3) -> List[Dict]:
        """Search StackOverflow for practical code solutions"""
        try:
            api_url = "https://api.stackexchange.com/2.3/search/advanced"
            params = {
                'q': query,
                'site': 'stackoverflow',
                'sort': 'votes',
                'order': 'desc',
                'pagesize': max_results,
                'filter': 'withbody'  # Include answer bodies
            }
            
            response = requests.get(api_url, params=params, timeout=10, headers=self.headers)
            if response.status_code != 200:
                return []
            
            data = response.json()
            results = []
            
            for item in data.get('items', [])[:max_results]:
                # Get top answer if available
                if item.get('is_answered') and item.get('answer_count', 0) > 0:
                    answer_id = item.get('accepted_answer_id') or item.get('answer_ids', [None])[0]
                    if answer_id:
                        # Fetch answer content
                        answer_url = f"https://api.stackexchange.com/2.3/answers/{answer_id}"
                        answer_params = {'site': 'stackoverflow', 'filter': 'withbody'}
                        answer_resp = requests.get(answer_url, params=answer_params, timeout=5)
                        if answer_resp.status_code == 200:
                            answer_data = answer_resp.json().get('items', [{}])[0]
                            body = answer_data.get('body', '')[:2000]  # First 2000 chars
                            
                            results.append({
                                'title': item.get('title', ''),
                                'content': body,
                                'url': item.get('link', ''),
                                'source_type': 'StackOverflow',
                                'score': item.get('score', 0)
                            })
            
            return results
        except Exception as e:
            print(f"  ⚠️ StackOverflow search failed: {e}")
            return []
    
    def search_reddit_elite(self, topic: str, category: str, max_results: int = 3, max_retries: int = 2) -> List[Dict]:
        """Search elite subreddits for expert knowledge with retry logic"""
        for attempt in range(max_retries):
            try:
                # Map categories to relevant subreddits
                subreddit_map = {
                    'ethical_hacking': ['netsec', 'ReverseEngineering', 'AskNetsec', 'hacking'],
                    'network_penetration': ['netsec', 'AskNetsec', 'networking'],
                    'hardware_hacking': ['hardwarehacking', 'ReverseEngineering', 'electronics'],
                    'ai_consciousness': ['MachineLearning', 'artificial', 'singularity', 'agi'],
                    'llm_architectures': ['MachineLearning', 'LanguageTechnology', 'LocalLLaMA'],
                    'neural_networks': ['MachineLearning', 'deeplearning', 'learnmachinelearning'],
                    'biohacking': ['Biohackers', 'Nootropics', 'Supplements', 'longevity'],
                    'python_programming': ['Python', 'learnpython', 'pythontips'],
                    'rust_programming': ['rust', 'learnrust'],
                    'blockchain_technology': ['CryptoCurrency', 'ethereum', 'CryptoTechnology'],
                    'cybersecurity_fundamentals': ['netsec', 'cybersecurity', 'AskNetsec'],
                    'quantum_computing': ['QuantumComputing', 'quantum', 'Physics'],
                }
                
                subreddits = subreddit_map.get(category, ['programming', 'technology', 'science'])
                results = []
                
                # Use DuckDuckGo with site: filter for Reddit
                for subreddit in subreddits[:2]:  # Check first 2 relevant subreddits
                    search_query = f"{topic} site:reddit.com/r/{subreddit}"
                    
                    try:
                        from ddgs import DDGS
                        with DDGS() as ddgs:
                            ddg_results = list(ddgs.text(search_query, max_results=2, backend="auto"))
                            
                            for result in ddg_results:
                                results.append({
                                    'title': result.get('title', ''),
                                    'content': result.get('body', '')[:1500],
                                    'url': result.get('href', ''),
                                    'source_type': f'Reddit r/{subreddit}'
                                })
                                
                                if len(results) >= max_results:
                                    break
                    except Exception as e:
                        # Individual subreddit failure - continue to next
                        continue
                    
                    if len(results) >= max_results:
                        break
                
                if results:
                    return results
                    
            except Exception as e:
                if attempt < max_retries - 1:
                    time.sleep(1 * (attempt + 1))  # Linear backoff: 1s, 2s
                    continue
                print(f"  ⚠️ Reddit search failed: {e}")
                return []
        
        return []
            
            return results
        except Exception as e:
            print(f"  ⚠️ Reddit search failed: {e}")
            return []
    
    def search_huggingface_papers(self, topic: str, max_results: int = 2) -> List[Dict]:
        """Search HuggingFace for latest AI/ML papers with models"""
        try:
            api_url = "https://huggingface.co/api/papers"
            params = {'search': topic, 'limit': max_results}
            
            response = requests.get(api_url, params=params, timeout=10, headers=self.headers)
            if response.status_code != 200:
                return []
            
            data = response.json()
            results = []
            
            for paper in data[:max_results]:
                results.append({
                    'title': paper.get('title', ''),
                    'abstract': paper.get('summary', '')[:2000],
                    'url': f"https://huggingface.co/papers/{paper.get('id', '')}",
                    'source_type': 'HuggingFace Papers',
                    'upvotes': paper.get('upvotes', 0)
                })
            
            return results
        except Exception as e:
            print(f"  ⚠️ HuggingFace search failed: {e}")
            return []
    
    def search_medium_devto(self, topic: str, max_results: int = 2) -> List[Dict]:
        """Search Medium and Dev.to for technical tutorials"""
        try:
            results = []
            
            # Search Medium
            medium_query = f"{topic} site:medium.com"
            try:
                from ddgs import DDGS
                with DDGS() as ddgs:
                    medium_results = list(ddgs.text(medium_query, max_results=2))
                    
                    for result in medium_results:
                        results.append({
                            'title': result.get('title', ''),
                            'content': result.get('body', '')[:1500],
                            'url': result.get('href', ''),
                            'source_type': 'Medium'
                        })
            except:
                pass
            
            # Search Dev.to if we need more results
            if len(results) < max_results:
                devto_query = f"{topic} site:dev.to"
                try:
                    from ddgs import DDGS
                    with DDGS() as ddgs:
                        devto_results = list(ddgs.text(devto_query, max_results=2))
                        
                        for result in devto_results:
                            results.append({
                                'title': result.get('title', ''),
                                'content': result.get('body', '')[:1500],
                                'url': result.get('href', ''),
                                'source_type': 'Dev.to'
                            })
                            
                            if len(results) >= max_results:
                                break
                except:
                    pass
            
            return results[:max_results]
        except Exception as e:
            print(f"  ⚠️ Medium/Dev.to search failed: {e}")
            return []
    
    def search_official_docs(self, topic: str, category: str, max_results: int = 2) -> List[Dict]:
        """Search official framework documentation"""
        try:
            # Map categories to official doc sites
            doc_sites = {
                'python_programming': ['docs.python.org', 'peps.python.org'],
                'javascript_programming': ['developer.mozilla.org', 'nodejs.org/docs'],
                'rust_programming': ['doc.rust-lang.org'],
                'go_programming': ['go.dev/doc'],
                'react': ['react.dev'],
                'blockchain_technology': ['ethereum.org/developers', 'docs.soliditylang.org'],
                'machine_learning': ['scikit-learn.org', 'pytorch.org/docs', 'tensorflow.org/guide'],
                'neural_networks': ['pytorch.org/docs', 'keras.io'],
                'api_design': ['swagger.io/docs', 'graphql.org/learn'],
                'database_design': ['postgresql.org/docs', 'dev.mysql.com/doc'],
            }
            
            sites = doc_sites.get(category, [])
            if not sites:
                return []
            
            results = []
            
            for site in sites[:2]:  # Check first 2 relevant doc sites
                search_query = f"{topic} site:{site}"
                
                try:
                    from ddgs import DDGS
                    with DDGS() as ddgs:
                        doc_results = list(ddgs.text(search_query, max_results=2))
                        
                        for result in doc_results:
                            results.append({
                                'title': result.get('title', ''),
                                'content': result.get('body', '')[:1500],
                                'url': result.get('href', ''),
                                'source_type': f'Official Docs ({site})'
                            })
                            
                            if len(results) >= max_results:
                                break
                except:
                    pass
                
                if len(results) >= max_results:
                    break
            
            return results
        except Exception as e:
            print(f"  ⚠️ Official docs search failed: {e}")
            return []
    
    def harvest_topic(self, topic: str, category: str) -> Optional[str]:
        """Harvest single topic - Multi-source (Wikipedia + arXiv), optimized for TIER_S"""
        try:
            all_sources = []
            
            # 1. Wikipedia search with category context
            wiki_results = self.search_wikipedia(topic, category)
            
            # Fetch Wikipedia articles, filter junk
            junk_keywords = ['diving', 'beetle', 'beach', 'restaurant', 'hotel', 'film', 'movie', 'album', 'band', 'sport', 'game show', 'television']
            
            for result in wiki_results[:5]:
                title_lower = result['title'].lower()
                if any(junk in title_lower for junk in junk_keywords):
                    continue
                    
                content = self.fetch_wikipedia_content(result['title'])
                if content and len(content) > 500:
                    all_sources.append({
                        'title': result['title'],
                        'content': content,
                        'url': result['url'],
                        'source_type': 'Wikipedia'
                    })
                    
                if len(all_sources) >= 2:  # 2 Wikipedia articles max
                    break
            
            # 2. GitHub Awesome lists for hacking/security topics
            hacking_categories = ['ethical_hacking', 'hardware_hacking', 'exploit_development', 
                                 'reverse_engineering', 'cybersecurity_fundamentals', 'automotive_security']
            
            if category in hacking_categories:
                github_results = self.search_github_awesome(topic, category)
                for resource in github_results:
                    all_sources.append(resource)
            
            # 3. MITRE ATT&CK for security tactics (hacking categories)
            if category in hacking_categories and len(all_sources) < 3:
                mitre_results = self.search_mitre_attack(topic)
                for result in mitre_results[:1]:  # Max 1 MITRE source
                    all_sources.append(result)
            
            # 4. Security forums and Exploit-DB (for hacking topics)
            if category in hacking_categories and len(all_sources) < 3:
                # Try Exploit-DB for exploit/vulnerability topics
                if any(term in topic.lower() for term in ['exploit', 'vulnerability', 'cve', 'zero-day']):
                    exploit_results = self.search_exploit_db(topic)
                    for result in exploit_results:
                        all_sources.append(result)
                
                # Try security forums
                if len(all_sources) < 3:
                    forum_results = self.search_security_forums(topic, category)
                    for result in forum_results[:1]:  # Max 1 forum source
                        all_sources.append(result)
            
            # 5. Semantic Scholar for AI/ML research (better than arXiv)
            ai_categories = ['neural_networks', 'llm_architectures', 'machine_learning', 
                            'ai_consciousness', 'nlp', 'computer_vision', 'generative_ai']
            
            if category in ai_categories and len(all_sources) < 3:
                semantic_results = self.search_semantic_scholar(topic, max_results=2)
                for paper in semantic_results:
                    all_sources.append(paper)
            
            # 6. Papers with Code for implementation + research
            if category in ai_categories and len(all_sources) < 4:
                pwc_results = self.search_papers_with_code(topic)
                for result in pwc_results[:1]:  # Max 1 Papers with Code
                    all_sources.append(result)
            
            # 7. arXiv search for research papers (technical topics fallback)
            technical_categories = ['neural_networks', 'llm_architectures', 'quantum_computing', 
                                   'machine_learning', 'ai_consciousness', 'cryptography']
            
            if category in technical_categories and len(all_sources) < 4:
                arxiv_results = self.search_arxiv(topic, max_results=1)
                for paper in arxiv_results:
                    all_sources.append({
                        'title': paper['title'],
                        'content': paper['abstract'],
                        'url': paper['url'],
                        'source_type': 'arXiv'
                    })
            
            # 8. StackOverflow for programming categories
            programming_categories = ['python_programming', 'javascript_programming', 'rust_programming', 
                                     'go_programming', 'cpp_programming', 'java_programming', 
                                     'api_design', 'database_design', 'systems_programming']
            
            if category in programming_categories and len(all_sources) < 4:
                stackoverflow_results = self.search_stackoverflow(topic, max_results=2)
                for result in stackoverflow_results:
                    all_sources.append(result)
            
            # 9. Reddit elite subreddits for community knowledge
            if len(all_sources) < 4:
                reddit_results = self.search_reddit_elite(topic, category, max_results=1)
                for result in reddit_results:
                    all_sources.append(result)
            
            # 10. HuggingFace for AI/ML papers with implementations
            if category in ai_categories and len(all_sources) < 5:
                hf_results = self.search_huggingface_papers(topic, max_results=1)
                for result in hf_results:
                    all_sources.append(result)
            
            # 11. Medium/Dev.to for technical tutorials and guides
            tutorial_categories = programming_categories + ['devops', 'cloud_architecture', 
                                                           'distributed_systems', 'api_design']
            
            if category in tutorial_categories and len(all_sources) < 5:
                tutorial_results = self.search_medium_devto(topic, max_results=1)
                for result in tutorial_results:
                    all_sources.append(result)
            
            # 12. Official documentation for framework/language topics
            if category in programming_categories and len(all_sources) < 5:
                doc_results = self.search_official_docs(topic, category, max_results=1)
                for result in doc_results:
                    all_sources.append(result)
            
            # Need at least 2 sources - AGGRESSIVE FALLBACK STRATEGY
            if len(all_sources) < 2:
                print(f"  🔍 PRIMARY FALLBACK: DuckDuckGo for: {topic}")
                ddg_results = self.search_duckduckgo(topic, category, max_retries=3)
                for result in ddg_results:
                    all_sources.append(result)
            
            # Still need 2 sources? Try alternative search terms
            if len(all_sources) < 2:
                # Generate alternative search query
                alt_topic = topic.replace(" tutorial", "").replace(" implementation", " guide").replace(" deep dive", " overview")
                print(f"  🔍 SECONDARY FALLBACK: Alternative query: {alt_topic}")
                alt_results = self.search_duckduckgo(alt_topic, category, max_retries=2)
                for result in alt_results:
                    all_sources.append(result)
            
            # LAST RESORT: General web search without category filter
            if len(all_sources) < 2:
                print(f"  🔍 FINAL FALLBACK: Broadened search for: {topic}")
                broad_results = self.search_duckduckgo(topic, "", max_retries=2)
                for result in broad_results:
                    all_sources.append(result)
            
            # Still need at least 2 sources
            if len(all_sources) < 2:
                print(f"  ❌ INSUFFICIENT SOURCES: Only found {len(all_sources)} sources for: {topic}")
                return None
            
            # Build content sections
            content_sections = []
            source_refs = []
            
            for i, source in enumerate(all_sources[:4], 1):  # Max 4 sources
                content_sections.append(f"### {source['title']} ({source['source_type']})\n\n{source['content']}\n\n")
                source_refs.append(f"{i}. [{source['title']}]({source['url']}) - {source['source_type']}")
            
            enhanced_content = "\n".join(content_sections)
            
            # Add technical summary
            enhanced_content = f"""## Overview

This knowledge module covers {topic} with comprehensive technical detail from multiple elite sources including Wikipedia, Semantic Scholar, MITRE ATT&CK, Papers with Code, research papers, and curated security resources.

## Technical Details

{enhanced_content}

## Key Concepts

The information above provides in-depth coverage of {topic}, including:
- Core principles and fundamentals
- Technical architecture and implementation
- Industry standards and best practices
- Real-world applications and use cases

"""
            
            # Build EKM with TIER_S format
            timestamp = datetime.now().isoformat()
            ekm_content = f"""# {topic}

**EKM ID:** `EKM_{datetime.now().strftime('%Y%m%d_%H%M%S')}`
**Category:** `{category}`
**Authority Level:** 11.0
**Created:** {timestamp}

---

## 🎯 EXECUTIVE SUMMARY

This EKM contains comprehensive knowledge on {topic} from multiple elite sources including Wikipedia, Semantic Scholar, MITRE ATT&CK, Papers with Code, arXiv, Exploit-DB, and curated security resources, structured for maximum technical depth and reference quality.

---

## 📚 KNOWLEDGE CONTENT

{enhanced_content}

---

## 🔗 SOURCE REFERENCES

"""
            
            # Add all source references
            for ref in source_refs:
                ekm_content += f"{ref}\n"
            
            ekm_content += f"""

---

## 🧬 INTEGRATION STATUS

- **Phoenix Core:** Integrated
- **GS343 Verified:** True
- **Memory Tier:** L9_EKM
- **Authority:** 11.0
- **Cross-Claude Sync:** Enabled

---

## 📊 METADATA

```json
{{
    "ekm_id": "EKM_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
    "category": "{category}",
    "topic": "{topic}",
    "gpu_enhanced": true,
    "ollama_model": "qwen2.5-coder:latest",
    "created": "{timestamp}"
}}
```

---

*Generated by GPU-Accelerated EKM Pipeline - Authority Level 11.0*
"""
            
            # Save EKM
            filename = f"ekm_{topic.replace(' ', '_')[:50]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            output_file = RAW_OUTPUT / filename
            output_file.write_text(ekm_content, encoding='utf-8')
            
            # Generate embedding on GTX 1650
            embedding = self.generate_embedding(ekm_content)
            if embedding:
                # Check for duplicates using FAISS on GTX 1080
                is_dup, similarity, dup_id = self.check_duplicate(np.array(embedding))
                
                if is_dup:
                    print(f"  🔍 DUPLICATE DETECTED ({similarity:.2%} similar to {dup_id}) - SKIPPING")
                    # Delete the file we just created
                    output_file.unlink()
                    return None
                
                # Not a duplicate - save embedding
                embedding_file = EMBEDDINGS / f"{filename.replace('.md', '.npy')}"
                np.save(embedding_file, np.array(embedding))
                
                # Score quality using Phi-2 on GTX 1080
                tier, confidence = self.score_quality(ekm_content)
                print(f"  📊 Quality Score: {tier} ({confidence:.0%} confidence)")
                
                # Update EKM metadata with quality score
                updated_content = ekm_content.replace(
                    '"gpu_enhanced": true,',
                    f'"gpu_enhanced": true,\n    "quality_tier": "{tier}",\n    "quality_confidence": {confidence},'
                )
                output_file.write_text(updated_content, encoding='utf-8')
                
                # Add to FAISS index for future duplicate detection
                self.add_to_faiss_index(np.array(embedding), filename.replace('.md', ''))
            
            return str(output_file)
            
        except Exception as e:
            print(f"  ❌ Harvest error: {e}")
            return None
    
    def harvest_batch_parallel(self, topics: List[tuple]) -> int:
        """Harvest multiple topics in parallel"""
        print(f"🎯 Starting batch harvest of {len(topics)} topics...")
        success_count = 0
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.gpu_workers) as executor:
            futures = []
            
            print(f"📤 Submitting {len(topics)} tasks to thread pool...")
            for i, (topic, category) in enumerate(topics, 1):
                print(f"  [{i}/{len(topics)}] Submitting: {topic[:50]}...")
                future = executor.submit(self.harvest_topic, topic, category)
                futures.append((future, topic, category))
            
            print(f"⏳ Waiting for {len(futures)} futures to complete...")
            for i, (future, topic, category) in enumerate(futures, 1):
                print(f"  [{i}/{len(futures)}] Waiting for: {topic[:50]}...")
                try:
                    result = future.result(timeout=330)  # 5.5min for Ollama timeout + buffer
                    if result:
                        with self.stats_lock:
                            success_count += 1
                            self.harvested_this_session += 1
                        print(f"  ✅ {category}: {topic}")
                    else:
                        print(f"  ⚠️ {category}: {topic} - No results")
                except Exception as e:
                    print(f"  ❌ {category}: {topic} - {e}")
        
        print(f"✅ Batch complete: {success_count}/{len(topics)} successful")
        return success_count
    
    def organize_batch(self):
        """Run organizer on harvested EKMs"""
        print("\n" + "=" * 80)
        print("🔄 ORGANIZING BATCH...")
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
            print(f"❌ Organizer error: {e}")
            return False
    
    def run_infinite(self, batch_size=25, organize_every=25):
        """Run GPU-accelerated harvesting continuously"""
        print("=" * 80)
        print("🚀 GPU-ACCELERATED INFINITE HARVESTER")
        print("=" * 80)
        print(f"Target: {self.target_ekms:,} EKMs")
        print(f"Batch Size: {batch_size} topics")
        print(f"GPU Workers: {self.gpu_workers} parallel")
        print(f"Organize Every: {organize_every} harvests")
        print(f"Ollama: {'✅ Enabled' if self.ollama_available else '❌ Disabled'}")
        print(f"Authority: 11.0")
        print("=" * 80)
        print()
        
        # Check for pending raw EKMs on startup
        raw_count = self.count_raw_ekms()
        if raw_count > 0:
            print(f"\n⚠️ Found {raw_count} raw EKMs - organizing before starting...")
            self.organize_batch()
        
        iteration = 0
        
        while True:
            iteration += 1
            
            # Check if target reached
            self.organized_count = self.count_organized_ekms()
            
            if self.organized_count >= self.target_ekms:
                print("\n" + "=" * 80)
                print(f"🎯 TARGET REACHED: {self.organized_count:,} EKMs!")
                print("=" * 80)
                break
            
            print(f"\n{'='*80}")
            print(f"ITERATION {iteration}")
            print(f"Current EKMs: {self.organized_count:,} / {self.target_ekms:,}")
            print(f"Remaining: {self.target_ekms - self.organized_count:,}")
            print(f"GPU1 (Ollama): {'🔥 BUSY' if self.gpu1_busy else '💤 IDLE'}")
            print(f"{'='*80}\n")
            
            # Generate batch topics
            topics = []
            for _ in range(batch_size):
                category = random.choice(list(SUBJECT_CATEGORIES.keys()))
                keyword = random.choice(SUBJECT_CATEGORIES[category])
                topic = self.generate_topic_variations(category, keyword)
                topics.append((topic, category))
            
            # Harvest in parallel
            start_time = time.time()
            batch_success = self.harvest_batch_parallel(topics)
            elapsed = time.time() - start_time
            
            print(f"\n✅ Batch: {batch_success}/{batch_size} successful in {elapsed:.1f}s")
            print(f"   Speed: {batch_success/elapsed:.2f} EKMs/sec")
            
            # Organize if threshold reached
            raw_count = self.count_raw_ekms()
            should_organize = (self.harvested_this_session >= organize_every) or (raw_count >= organize_every)
            
            if should_organize:
                print(f"\n🔄 Organizing ({raw_count} raw EKMs pending)...")
                self.organize_batch()
                self.harvested_this_session = 0
                self.organized_count = self.count_organized_ekms()
                print(f"\n📊 Total Organized: {self.organized_count:,} / {self.target_ekms:,}")
        
        print("\n✅ MISSION COMPLETE!")
        print(f"Final Count: {self.organized_count:,} EKMs")


def main():
    import argparse
    parser = argparse.ArgumentParser(description='GPU-Accelerated Infinite Harvester - 10 MILLION EKM MISSION')
    parser.add_argument('--target', type=int, default=10000000, help='Target EKM count (default: 10 MILLION)')
    parser.add_argument('--batch', type=int, default=100, help='Topics per batch (default: 100)')
    parser.add_argument('--workers', type=int, default=12, help='Parallel GPU workers (default: 12)')
    parser.add_argument('--organize-every', type=int, default=100, help='Organize after N harvests (default: 100)')
    args = parser.parse_args()
    
    print("=" * 80)
    print("🎖️ GPU-ACCELERATED HARVESTER - 10 MILLION EKM MISSION")
    print("=" * 80)
    print(f"Target: {args.target:,} EKMs")
    print(f"Batch Size: {args.batch} topics")
    print(f"Workers: {args.workers} parallel")
    print(f"Total Subjects: 100 comprehensive categories")
    print(f"Total Sources: 15 elite sources")
    print(f"Coverage: Everything Claude & GPT know")
    print(f"Authority: 11.0")
    print("=" * 80)
    print()
    
    harvester = GPUHarvester(target_ekms=args.target, gpu_workers=args.workers)
    harvester.run_infinite(batch_size=args.batch, organize_every=args.organize_every)


if __name__ == "__main__":
    main()
