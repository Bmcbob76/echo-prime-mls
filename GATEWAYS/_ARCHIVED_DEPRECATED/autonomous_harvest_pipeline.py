"""
AUTONOMOUS HARVEST PIPELINE - Authority 11.0
Harvests all topics → Organizes → Updates index → Reports progress
Target: 10,000 EKMs
"""

import json
import subprocess
import time
from pathlib import Path
from datetime import datetime

# Paths
HARVEST_QUEUE = Path('M:/MEMORY_ORCHESTRATION/MASSIVE_HARVEST_QUEUE.json')
ORGANIZER = Path('P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS/autonomous_organizer.py')
INDEX_REBUILDER = Path('P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS/rebuild_search_index.py')
PYTHON = 'H:/Tools/python.exe'

def get_current_count():
    """Get current EKM count from search index"""
    index_path = Path('M:/MEMORY_ORCHESTRATION/L9_EKM/ORGANIZED/SEARCH_INDEX.json')
    if index_path.exists():
        index = json.loads(index_path.read_text())
        return index.get('total_ekms', 0)
    return 0

def harvest_topic(topic_data):
    """Harvest a single topic using MCP tool"""
    topic = topic_data['topic']
    depth = topic_data.get('depth', 3)
    
    print(f"  📥 Harvesting: {topic}")
    
    # This would call the MCP harvester tool
    # For now, simulate or use subprocess
    # harv_harvest_topic(topic=topic, depth=depth, generate_ekm=True)
    
    return True

def organize_and_update():
    """Run organizer and rebuild index"""
    # Run organizer
    subprocess.run([PYTHON, str(ORGANIZER)], check=True)
    
    # Rebuild index
    subprocess.run([PYTHON, str(INDEX_REBUILDER)], check=True)

def harvest_all_topics():
    """Harvest all topics in queue"""
    print("🚀 AUTONOMOUS HARVEST PIPELINE - Starting...")
    print(f"Started: {datetime.now().isoformat()}\n")
    
    # Load queue
    queue = json.loads(HARVEST_QUEUE.read_text())
    topics = queue['topics']
    
    initial_count = get_current_count()
    print(f"Initial EKM count: {initial_count}")
    print(f"Topics to harvest: {len(topics)}\n")
    
    # Harvest in batches of 10
    batch_size = 10
    for i in range(0, len(topics), batch_size):
        batch = topics[i:i+batch_size]
        batch_num = i // batch_size + 1
        
        print(f"\n{'='*60}")
        print(f"BATCH {batch_num} - Topics {i+1} to {min(i+batch_size, len(topics))}")
        print(f"{'='*60}")
        
        # Harvest each topic in batch
        for topic_data in batch:
            try:
                harvest_topic(topic_data)
                time.sleep(2)  # Rate limiting
            except Exception as e:
                print(f"  ❌ Failed: {e}")
        
        # Organize and update index after each batch
        print(f"\n  🔄 Organizing batch {batch_num}...")
        try:
            organize_and_update()
            current_count = get_current_count()
            print(f"  ✅ Current total: {current_count} EKMs")
            
            # Report every 100 EKMs
            if current_count % 100 < batch_size:
                print(f"\n{'*'*60}")
                print(f"PROGRESS REPORT: {current_count}/10,000 EKMs")
                print(f"{'*'*60}\n")
        
        except Exception as e:
            print(f"  ⚠️ Organization error: {e}")
    
    # Final report
    final_count = get_current_count()
    print(f"\n{'='*60}")
    print(f"HARVEST COMPLETE")
    print(f"{'='*60}")
    print(f"Initial: {initial_count} EKMs")
    print(f"Final: {final_count} EKMs")
    print(f"Generated: {final_count - initial_count} new EKMs")
    print(f"Completed: {datetime.now().isoformat()}")
