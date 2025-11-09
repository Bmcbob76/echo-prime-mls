"""
AUTOMATED HARVESTER → HARVESTERS GATEWAY MCP INTEGRATION
Authority Level: 11.0
Purpose: Connect harvest queue processor to MCP harvesting tools

Flow:
1. Read HARVEST_QUEUE.json
2. Process topics sequentially
3. Call harv_harvest_topic via MCP
4. Auto-generate EKM via harv_generate_ekm
5. Track progress in HARVEST_TRACKER.json
"""

import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List

class AutomatedHarvesterMCP:
    def __init__(self):
        self.m_drive = Path("M:/MEMORY_ORCHESTRATION")
        self.harvest_queue = self.m_drive / "HARVEST_QUEUE.json"
        self.harvest_tracker = self.m_drive / "HARVEST_TRACKER.json"
        
        # Load existing tracker or create new
        if self.harvest_tracker.exists():
            self.tracker = json.loads(self.harvest_tracker.read_text())
        else:
            self.tracker = {
                "completed": [],
                "failed": [],
                "in_progress": [],
                "last_updated": datetime.now().isoformat(),
                "stats": {
                    "total_harvests": 0,
                    "successful": 0,
                    "failed": 0,
                    "ekms_generated": 0
                }
            }
        
        self.queue_data = None
    
    def load_queue(self):
        """Load harvest queue"""
        if not self.harvest_queue.exists():
            raise FileNotFoundError(f"Harvest queue not found: {self.harvest_queue}")
        
        self.queue_data = json.loads(self.harvest_queue.read_text())
        print(f"📋 Loaded {self.queue_data['total_topics']} topics from harvest queue")
        return self.queue_data
    
    def harvest_topic_via_mcp(self, topic: Dict) -> Dict:
        """
        Harvest topic using harvesters-gateway MCP tool
        
        NOTE: This requires MCP tool integration via Claude.
        When Claude calls this function, it should invoke:
        harv_harvest_topic(topic=topic['topic'], depth=3, generate_ekm=True)
        """
        topic_name = topic['topic']
        domain = topic['domain']
        
        print(f"\n🔍 Harvesting: {topic_name} (domain: {domain})")
        
        # Mark as in progress
        self.tracker["in_progress"].append({
            "topic": topic_name,
            "domain": domain,
            "started": datetime.now().isoformat()
        })
        self.save_tracker()
        
        # This is a placeholder - actual MCP call happens via Claude
        # Claude will invoke: harv_harvest_topic(topic=topic_name, depth=3, generate_ekm=True)
        result = {
            "topic": topic_name,
            "status": "mcp_call_required",
            "message": "Claude should call harv_harvest_topic with this topic"
        }
        
        return result
    
    def process_batch(self, batch_size: int = 10, delay_seconds: int = 5):
        """Process batch of topics from queue"""
        if not self.queue_data:
            self.load_queue()
        
        topics = self.queue_data['topics']
        
        # Filter out already completed topics
        completed_hashes = {t['hash'] for t in self.tracker['completed']}
        pending_topics = [t for t in topics if t['hash'] not in completed_hashes]
        
        if not pending_topics:
            print("✅ All topics in queue have been processed!")
            return
        
        # Process batch
        batch = pending_topics[:batch_size]
        
        print(f"\n🚀 Processing batch of {len(batch)} topics")
        print(f"   Total pending: {len(pending_topics)}")
        print(f"   Completed: {len(self.tracker['completed'])}")
        print()
        
        for i, topic in enumerate(batch, 1):
            print(f"[{i}/{len(batch)}] {topic['topic']}")
            
            result = self.harvest_topic_via_mcp(topic)
            
            # In real execution, Claude will call MCP and return results
            # For now, this is a coordination script
            
            # Delay between harvests to avoid rate limits
            if i < len(batch):
                time.sleep(delay_seconds)
        
        print(f"\n📊 Batch processing initiated")
        print(f"   Next step: Claude should call harv_harvest_topic for each topic")
    
    def mark_completed(self, topic_hash: str, ekm_id: str):
        """Mark topic as completed"""
        # Remove from in_progress
        self.tracker["in_progress"] = [t for t in self.tracker["in_progress"] if t.get("hash") != topic_hash]
        
        # Add to completed
        self.tracker["completed"].append({
            "hash": topic_hash,
            "ekm_id": ekm_id,
            "completed": datetime.now().isoformat()
        })
        
        self.tracker["stats"]["successful"] += 1
        self.tracker["stats"]["ekms_generated"] += 1
        self.save_tracker()
    
    def mark_failed(self, topic_hash: str, error: str):
        """Mark topic as failed"""
        # Remove from in_progress
        self.tracker["in_progress"] = [t for t in self.tracker["in_progress"] if t.get("hash") != topic_hash]
        
        # Add to failed
        self.tracker["failed"].append({
            "hash": topic_hash,
            "error": error,
            "failed": datetime.now().isoformat()
        })
        
        self.tracker["stats"]["failed"] += 1
        self.save_tracker()
    
    def save_tracker(self):
        """Save harvest tracker"""
        self.tracker["last_updated"] = datetime.now().isoformat()
        self.harvest_tracker.write_text(json.dumps(self.tracker, indent=2))
    
    def get_status(self) -> Dict:
        """Get current harvest status"""
        return {
            "total_in_queue": self.queue_data['total_topics'] if self.queue_data else 0,
            "completed": len(self.tracker['completed']),
            "failed": len(self.tracker['failed']),
            "in_progress": len(self.tracker['in_progress']),
            "ekms_generated": self.tracker["stats"]["ekms_generated"]
        }

if __name__ == "__main__":
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  AUTOMATED HARVESTER → MCP INTEGRATION                    ║")
    print("║  Authority Level: 11.0                                    ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    
    harvester = AutomatedHarvesterMCP()
    harvester.load_queue()
    
    status = harvester.get_status()
    print(f"📊 Current Status:")
    print(f"   Queue: {status['total_in_queue']} topics")
    print(f"   Completed: {status['completed']}")
    print(f"   Failed: {status['failed']}")
    print(f"   In Progress: {status['in_progress']}")
    print(f"   EKMs Generated: {status['ekms_generated']}")
    print()
    print("ℹ️  To start harvesting, Claude should call harv_harvest_topic")
    print("   for each topic in the queue with generate_ekm=True")
