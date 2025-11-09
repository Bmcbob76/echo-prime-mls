"""
Automated Harvester - Processes HARVEST_QUEUE.json
Authority Level: 11.0
"""

import os
import json
import time
from datetime import datetime
from pathlib import Path
import subprocess
import sys

class AutomatedHarvester:
    def __init__(self):
        self.m_drive = Path("M:/MEMORY_ORCHESTRATION")
        self.queue_file = self.m_drive / "HARVEST_QUEUE.json"
        self.tracker_file = self.m_drive / "HARVEST_TRACKER.json"
        self.python_exe = Path("H:/Tools/python.exe")
        self.ekm_generator = Path("P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS/ekm_generator.py")
        
    def load_queue(self):
        """Load harvest queue"""
        if not self.queue_file.exists():
            print("❌ No harvest queue found!")
            print(f"   Run harvest_targeting.py first to generate queue")
            return None
            
        with open(self.queue_file, 'r') as f:
            queue = json.load(f)
        
        print(f"📋 Loaded queue: {len(queue['topics'])} topics")
        return queue
    
    def load_tracker(self):
        """Load harvest tracker"""
        if self.tracker_file.exists():
            with open(self.tracker_file, 'r') as f:
                return json.load(f)
        return {
            'harvested_topics': [],
            'last_harvest': {},
            'total_harvests': 0,
            'failed_harvests': []
        }
    
    def save_tracker(self, tracker):
        """Save harvest tracker"""
        with open(self.tracker_file, 'w') as f:
            json.dump(tracker, indent=2, fp=f)
    
    def harvest_topic(self, topic_data):
        """
        Harvest a single topic using MCP harvesters-gateway
        Returns: (success, raw_harvest_file)
        """
        topic = topic_data['topic']
        domain = topic_data['domain']
        priority = topic_data['priority']
        
        print(f"\n🌾 Harvesting: [{domain}] {topic}")
        print(f"   Priority: {priority}")
        
        # NOTE: This would call the MCP harvester tool
        # For now, return mock success for demonstration
        # In production: call harv_harvest_topic via MCP
        
        print(f"   ⚠️ MCP harvester integration needed")
        print(f"   TODO: Call harvesters-gateway:harv_harvest_topic")
        
        return False, None
    
    def process_ekm(self, raw_harvest_file):
        """Process raw harvest into EKM"""
        print(f"   🔧 Processing EKM...")
        
        try:
            # Call EKM generator
            result = subprocess.run(
                [str(self.python_exe), str(self.ekm_generator), str(raw_harvest_file)],
                capture_output=True,
                text=True,
                timeout=30
            )
            
            if result.returncode == 0:
                print(f"   ✅ EKM generated")
                return True, result.stdout
            else:
                print(f"   ❌ EKM generation failed")
                print(f"   Error: {result.stderr}")
                return False, None
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")
            return False, None
    
    def process_queue(self, max_harvests=10, delay=5):
        """Process harvest queue"""
        print("=" * 60)
        print("🤖 AUTOMATED HARVESTER - AUTHORITY 11.0")
        print("=" * 60)
        
        queue = self.load_queue()
        if not queue:
            return
        
        tracker = self.load_tracker()
        harvested_count = 0
        success_count = 0
        failed_count = 0
        
        print(f"🎯 Processing up to {max_harvests} harvests")
        print(f"⏱️ Delay between harvests: {delay}s")
        print()
        
        for topic_data in queue['topics']:
            topic_hash = topic_data['hash']
            
            # Skip if already harvested
            if topic_hash in tracker.get('harvested_topics', []):
                continue
            
            if harvested_count >= max_harvests:
                print(f"\n✅ Reached max harvests limit ({max_harvests})")
                break
            
            # Harvest topic
            success, raw_file = self.harvest_topic(topic_data)
            
            if success and raw_file:
                # Process into EKM
                ekm_success, ekm_output = self.process_ekm(raw_file)
                
                if ekm_success:
                    # Mark as harvested
                    tracker['harvested_topics'].append(topic_hash)
                    tracker['last_harvest'][topic_hash] = datetime.now().isoformat()
                    success_count += 1
                else:
                    tracker['failed_harvests'].append({
                        'hash': topic_hash,
                        'topic': topic_data['topic'],
                        'timestamp': datetime.now().isoformat(),
                        'reason': 'ekm_generation_failed'
                    })
                    failed_count += 1
            else:
                tracker['failed_harvests'].append({
                    'hash': topic_hash,
                    'topic': topic_data['topic'],
                    'timestamp': datetime.now().isoformat(),
                    'reason': 'harvest_failed'
                })
                failed_count += 1
            
            harvested_count += 1
            tracker['total_harvests'] = len(tracker.get('harvested_topics', []))
            self.save_tracker(tracker)
            
            # Delay between harvests
            if harvested_count < max_harvests:
                print(f"   ⏱️ Waiting {delay}s...")
                time.sleep(delay)
        
        print("\n" + "=" * 60)
        print("✅ HARVEST BATCH COMPLETE")
        print("=" * 60)
        print(f"📊 Attempted: {harvested_count}")
        print(f"✅ Success: {success_count}")
        print(f"❌ Failed: {failed_count}")
        print(f"📈 Total Harvested: {tracker['total_harvests']}")
        print(f"📋 Queue Remaining: {len(queue['topics']) - len(tracker.get('harvested_topics', []))}")
        
        print(f"\n⚠️ NOTE: MCP integration required for full automation")
        print(f"   Add MCP calls to harvesters-gateway in harvest_topic()")

if __name__ == "__main__":
    harvester = AutomatedHarvester()
    
    # Process 10 harvests with 5s delay between each
    harvester.process_queue(max_harvests=10, delay=5)
