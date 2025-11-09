#!/usr/bin/env python3
"""
AUTONOMOUS HARVESTERS DAEMON
Runs 24/7 background harvesting to continuously build EKMs

Features:
- Web topic harvesting every N minutes
- URL queue processing
- Auto-EKM generation
- Stats tracking
- Integration with Master Launcher
"""

import asyncio
import logging
from pathlib import Path
from datetime import datetime, timedelta
import json
import random

# Reuse harvester logic
import sys
CURRENT_FILE = Path(__file__).resolve()
GATEWAYS_DIR = CURRENT_FILE.parent
sys.path.insert(0, str(GATEWAYS_DIR))

from HARVESTERS_GATEWAY.harvesters_gateway_mcp import harvest_stats, EKM_DIR

MLS_ROOT = CURRENT_FILE.parents[1]
log_dir = MLS_ROOT / "logs"
log_dir.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - AUTONOMOUS_HARVESTER - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_dir / "autonomous_harvester.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("AUTONOMOUS_HARVESTER")

# Knowledge topics queue for continuous harvesting
KNOWLEDGE_TOPICS = [
    "artificial intelligence latest developments",
    "machine learning breakthroughs 2025",
    "quantum computing advances",
    "AI safety research",
    "neural network architectures",
    "prompt engineering techniques",
    "large language model optimization",
    "AI consciousness theories",
    "edge computing innovations",
    "autonomous systems technology"
]

HARVEST_INTERVAL_MINUTES = 5  # Harvest every 5 minutes (12x per hour, 288x per day)
DAILY_TOPIC_ROTATION = True

class AutonomousHarvester:
    def __init__(self):
        self.running = False
        self.harvest_count = 0
        self.last_harvest = None
        self.topic_index = 0
        
    async def harvest_topic(self, topic: str):
        """Perform web harvest on topic"""
        try:
            import requests
            from bs4 import BeautifulSoup
            
            logger.info(f"Harvesting: {topic}")
            
            search_url = f"https://html.duckduckgo.com/html/?q={topic.replace(' ', '+')}"
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            
            response = requests.get(search_url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            results = []
            for result in soup.find_all('div', class_='result')[:3]:
                title_elem = result.find('a', class_='result__a')
                snippet_elem = result.find('a', class_='result__snippet')
                if title_elem and snippet_elem:
                    results.append({
                        "title": title_elem.get_text(strip=True),
                        "snippet": snippet_elem.get_text(strip=True),
                        "url": title_elem.get('href', '')
                    })
            
            # Generate EKM
            content = f"# Autonomous Harvest: {topic}\n\n"
            content += f"**Harvested:** {datetime.now().isoformat()}\n"
            content += f"**Harvest #:** {self.harvest_count + 1}\n\n"
            content += "---\n\n## Search Results\n\n"
            
            for i, res in enumerate(results, 1):
                content += f"### {i}. {res['title']}\n\n"
                content += f"{res['snippet']}\n\n"
                content += f"**Source:** {res['url']}\n\n"
            
            ekm_file = EKM_DIR / f"autonomous_ekm_{topic.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            ekm_file.write_text(content, encoding="utf-8")
            
            self.harvest_count += 1
            self.last_harvest = datetime.now()
            
            logger.info(f"✅ EKM generated: {ekm_file.name} ({len(results)} results)")
            return True
            
        except Exception as e:
            logger.error(f"Harvest failed: {e}")
            return False
    
    async def run_continuous(self):
        """Main 24/7 harvesting loop"""
        self.running = True
        logger.info("🚀 Autonomous Harvester STARTED - 24/7 mode")
        logger.info(f"Harvest interval: {HARVEST_INTERVAL_MINUTES} minutes")
        logger.info(f"Topics in rotation: {len(KNOWLEDGE_TOPICS)}")
        
        while self.running:
            try:
                # Get next topic
                if DAILY_TOPIC_ROTATION:
                    # Rotate through topics
                    topic = KNOWLEDGE_TOPICS[self.topic_index % len(KNOWLEDGE_TOPICS)]
                    self.topic_index += 1
                else:
                    # Random topic
                    topic = random.choice(KNOWLEDGE_TOPICS)
                
                # Harvest
                await self.harvest_topic(topic)
                
                # Wait for next harvest
                logger.info(f"💤 Sleeping for {HARVEST_INTERVAL_MINUTES} minutes...")
                await asyncio.sleep(HARVEST_INTERVAL_MINUTES * 60)
                
            except KeyboardInterrupt:
                logger.info("🛑 Shutdown requested")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Error in main loop: {e}")
                await asyncio.sleep(60)  # Wait 1 min on error
        
        logger.info(f"✅ Shutdown complete. Total harvests: {self.harvest_count}")

async def main():
    harvester = AutonomousHarvester()
    await harvester.run_continuous()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n🛑 Autonomous Harvester stopped")
