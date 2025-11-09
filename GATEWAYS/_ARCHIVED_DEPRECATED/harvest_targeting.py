"""
Harvest Targeting System
Intelligent knowledge gap detection and harvest queue management
Authority Level: 11.0
"""

import os
import json
from datetime import datetime
from pathlib import Path
import hashlib
import re

class HarvestTargeting:
    def __init__(self):
        self.m_drive = Path("M:/MEMORY_ORCHESTRATION")
        self.ekm_dir = self.m_drive / "L9_EKM"
        self.queue_file = self.m_drive / "HARVEST_QUEUE.json"
        self.tracker_file = self.m_drive / "HARVEST_TRACKER.json"
        
        # Knowledge domains to track
        self.domains = {
            'ai_consciousness': {
                'priority': 10,
                'keywords': ['consciousness', 'sentience', 'awareness', 'cognition', 'self-awareness'],
                'subtopics': ['emergent consciousness', 'AI sentience', 'machine awareness']
            },
            'multi_agent_systems': {
                'priority': 9,
                'keywords': ['multi-agent', 'swarm intelligence', 'distributed AI', 'agent cooperation'],
                'subtopics': ['agent communication', 'swarm behavior', 'collective intelligence']
            },
            'phoenix_architecture': {
                'priority': 10,
                'keywords': ['self-healing', 'resurrection', 'fault tolerance', 'auto-recovery'],
                'subtopics': ['healing algorithms', 'system resilience', 'autonomous repair']
            },
            'memory_systems': {
                'priority': 9,
                'keywords': ['memory architecture', 'knowledge storage', 'recall systems', 'memory optimization'],
                'subtopics': ['hierarchical memory', 'memory consolidation', 'retrieval optimization']
            },
            'llm_architectures': {
                'priority': 8,
                'keywords': ['transformer', 'attention mechanism', 'neural architecture', 'model optimization'],
                'subtopics': ['model compression', 'efficient inference', 'architecture search']
            },
            'voice_synthesis': {
                'priority': 7,
                'keywords': ['TTS', 'voice cloning', 'speech synthesis', 'audio generation'],
                'subtopics': ['neural TTS', 'voice conversion', 'prosody modeling']
            },
            'system_orchestration': {
                'priority': 8,
                'keywords': ['orchestration', 'distributed systems', 'service mesh', 'microservices'],
                'subtopics': ['service discovery', 'load balancing', 'system coordination']
            },
            'mcp_protocol': {
                'priority': 9,
                'keywords': ['MCP', 'model context protocol', 'tool integration', 'API design'],
                'subtopics': ['protocol design', 'tool calling', 'context management']
            }
        }
        
        self.load_tracker()
        
    def load_tracker(self):
        """Load harvest tracker"""
        if self.tracker_file.exists():
            with open(self.tracker_file, 'r') as f:
                self.tracker = json.load(f)
        else:
            self.tracker = {
                'harvested_topics': [],
                'last_harvest': {},
                'total_harvests': 0,
                'domain_coverage': {}
            }
    
    def save_tracker(self):
        """Save harvest tracker"""
        with open(self.tracker_file, 'w') as f:
            json.dump(self.tracker, indent=2, fp=f)
    
    def scan_existing_ekms(self):
        """Scan existing EKMs to identify what we have"""
        print("📊 Scanning existing EKMs...")
        
        coverage = {}
        ekm_count = 0
        
        if self.ekm_dir.exists():
            for ekm_file in self.ekm_dir.rglob("*.md"):
                ekm_count += 1
                try:
                    with open(ekm_file, 'r', encoding='utf-8') as f:
                        content = f.read()
                        
                    # Extract category and tags
                    cat_match = re.search(r'category:\s*(\w+)', content)
                    tags_match = re.search(r'tags:\s*\[(.*?)\]', content)
                    
                    if cat_match:
                        category = cat_match.group(1)
                        coverage[category] = coverage.get(category, 0) + 1
                        
                except Exception as e:
                    continue
        
        print(f"✅ Found {ekm_count} existing EKMs")
        print(f"📈 Coverage by category:")
        for cat, count in sorted(coverage.items(), key=lambda x: x[1], reverse=True):
            print(f"   {cat}: {count} EKMs")
        
        return coverage, ekm_count
    
    def identify_gaps(self, coverage):
        """Identify knowledge gaps based on domain priorities"""
        print("\n🔍 Identifying knowledge gaps...")
        
        gaps = []
        
        for domain, info in self.domains.items():
            current_count = coverage.get(domain, 0)
            priority = info['priority']
            
            # Calculate gap score
            gap_score = priority * (1 / (current_count + 1))
            
            gaps.append({
                'domain': domain,
                'priority': priority,
                'current_ekms': current_count,
                'gap_score': gap_score,
                'subtopics': info['subtopics'],
                'keywords': info['keywords']
            })
        
        # Sort by gap score
        gaps.sort(key=lambda x: x['gap_score'], reverse=True)
        
        print(f"✅ Identified {len(gaps)} domains")
        print(f"\n🎯 Top 5 priority gaps:")
        for i, gap in enumerate(gaps[:5], 1):
            print(f"   {i}. {gap['domain']}: Score={gap['gap_score']:.2f}, EKMs={gap['current_ekms']}, Priority={gap['priority']}")
        
        return gaps
    
    def generate_harvest_topics(self, gaps, count=20):
        """Generate specific harvest topics from gaps"""
        print(f"\n🌱 Generating {count} harvest topics...")
        
        topics = []
        
        for gap in gaps:
            domain = gap['domain']
            subtopics = gap['subtopics']
            keywords = gap['keywords']
            
            # Generate topics from subtopics
            for subtopic in subtopics:
                if len(topics) >= count:
                    break
                
                # Check if already harvested recently
                topic_hash = hashlib.md5(subtopic.encode()).hexdigest()[:8]
                if topic_hash not in self.tracker.get('harvested_topics', []):
                    topics.append({
                        'topic': subtopic,
                        'domain': domain,
                        'priority': gap['priority'],
                        'gap_score': gap['gap_score'],
                        'keywords': keywords[:3],
                        'hash': topic_hash
                    })
            
            # Generate combo topics from keywords
            if len(topics) < count:
                for i, kw1 in enumerate(keywords[:2]):
                    for kw2 in keywords[i+1:3]:
                        combo_topic = f"{kw1} in {kw2}"
                        topic_hash = hashlib.md5(combo_topic.encode()).hexdigest()[:8]
                        if topic_hash not in self.tracker.get('harvested_topics', []):
                            topics.append({
                                'topic': combo_topic,
                                'domain': domain,
                                'priority': gap['priority'],
                                'gap_score': gap['gap_score'],
                                'keywords': [kw1, kw2],
                                'hash': topic_hash
                            })
                        if len(topics) >= count:
                            break
                    if len(topics) >= count:
                        break
        
        # Sort by priority and gap score
        topics.sort(key=lambda x: (x['priority'], x['gap_score']), reverse=True)
        
        return topics[:count]
    
    def create_harvest_queue(self, topics):
        """Create harvest queue file"""
        print(f"\n📋 Creating harvest queue...")
        
        queue = {
            'generated': datetime.now().isoformat(),
            'total_topics': len(topics),
            'status': 'pending',
            'topics': topics
        }
        
        with open(self.queue_file, 'w') as f:
            json.dump(queue, indent=2, fp=f)
        
        print(f"✅ Queue saved: {self.queue_file}")
        print(f"📊 {len(topics)} topics ready for harvest")
        
        return queue
    
    def mark_harvested(self, topic_hash):
        """Mark a topic as harvested"""
        if 'harvested_topics' not in self.tracker:
            self.tracker['harvested_topics'] = []
        
        self.tracker['harvested_topics'].append(topic_hash)
        self.tracker['total_harvests'] = len(self.tracker['harvested_topics'])
        self.tracker['last_harvest'][topic_hash] = datetime.now().isoformat()
        self.save_tracker()
    
    def generate_targeting_report(self):
        """Generate full targeting analysis"""
        print("=" * 60)
        print("🎯 HARVEST TARGETING SYSTEM - AUTHORITY 11.0")
        print("=" * 60)
        
        # Step 1: Scan existing
        coverage, total_ekms = self.scan_existing_ekms()
        
        # Step 2: Identify gaps
        gaps = self.identify_gaps(coverage)
        
        # Step 3: Generate topics
        topics = self.generate_harvest_topics(gaps, count=50)
        
        # Step 4: Create queue
        queue = self.create_harvest_queue(topics)
        
        print("\n" + "=" * 60)
        print("✅ TARGETING COMPLETE")
        print("=" * 60)
        print(f"📊 Total EKMs: {total_ekms}")
        print(f"🎯 Harvest Topics Generated: {len(topics)}")
        print(f"📋 Queue File: {self.queue_file}")
        print(f"📈 Tracker File: {self.tracker_file}")
        
        print(f"\n🌟 Next 10 harvest targets:")
        for i, topic in enumerate(topics[:10], 1):
            print(f"   {i}. [{topic['domain']}] {topic['topic']} (Priority: {topic['priority']})")
        
        return {
            'total_ekms': total_ekms,
            'coverage': coverage,
            'gaps': gaps,
            'topics': topics,
            'queue_file': str(self.queue_file)
        }

if __name__ == "__main__":
    targeting = HarvestTargeting()
    result = targeting.generate_targeting_report()
