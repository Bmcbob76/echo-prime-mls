"""
FIXED AUTONOMOUS HARVESTER - Multiple fallback methods
Authority Level 11.0
"""

import json
import requests
from pathlib import Path
from datetime import datetime
import time
import random

# Paths
TARGETS_FILE = Path("M:/MEMORY_ORCHESTRATION/AUTONOMOUS_HARVEST_TARGETS_1000.json")
RAW_OUTPUT = Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output")
PROGRESS_FILE = Path("M:/MEMORY_ORCHESTRATION/HARVEST_PROGRESS.json")

class ImprovedHarvester:
    """More robust harvester with multiple fallback methods"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        }
        self.delay = 3
        RAW_OUTPUT.mkdir(parents=True, exist_ok=True)
    
    def search_wikipedia(self, query):
        """Search Wikipedia API - very reliable"""
        try:
            api_url = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'list': 'search',
                'srsearch': query,
                'format': 'json',
                'srlimit': 3
            }
            
            response = requests.get(api_url, params=params, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return []
            
            data = response.json()
            results = []
            
            for item in data.get('query', {}).get('search', []):
                title = item['title']
                snippet = item['snippet'].replace('<span class="searchmatch">', '').replace('</span>', '')
                page_id = item['pageid']
                
                results.append({
                    'title': title,
                    'url': f"https://en.wikipedia.org/wiki/{title.replace(' ', '_')}",
                    'snippet': snippet,
                    'source': 'Wikipedia'
                })
            
            return results
            
        except Exception as e:
            print(f"  ⚠️ Wikipedia error: {e}")
            return []
    
    def fetch_wikipedia_content(self, title):
        """Fetch Wikipedia article content"""
        try:
            api_url = "https://en.wikipedia.org/w/api.php"
            params = {
                'action': 'query',
                'prop': 'extracts',
                'exintro': True,
                'explaintext': True,
                'titles': title,
                'format': 'json'
            }
            
            response = requests.get(api_url, params=params, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return ""
            
            data = response.json()
            pages = data.get('query', {}).get('pages', {})
            
            for page_id, page_data in pages.items():
                if 'extract' in page_data:
                    return page_data['extract'][:3000]
            
            return ""
            
        except Exception as e:
            return f"Error fetching Wikipedia content: {e}"
    
    def search_arxiv(self, query):
        """Search arXiv for academic papers"""
        try:
            api_url = "http://export.arxiv.org/api/query"
            params = {
                'search_query': f'all:{query}',
                'start': 0,
                'max_results': 2
            }
            
            response = requests.get(api_url, params=params, headers=self.headers, timeout=10)
            if response.status_code != 200:
                return []
            
            # Parse XML response (simple approach)
            content = response.text
            results = []
            
            # Very basic XML parsing - just extract what we need
            entries = content.split('<entry>')
            for entry in entries[1:3]:  # Skip first split (before first entry)
                if '<title>' in entry and '<summary>' in entry:
                    title_start = entry.find('<title>') + 7
                    title_end = entry.find('</title>')
                    title = entry[title_start:title_end].strip()
                    
                    summary_start = entry.find('<summary>') + 9
                    summary_end = entry.find('</summary>')
                    summary = entry[summary_start:summary_end].strip()[:500]
                    
                    id_start = entry.find('<id>') + 4
                    id_end = entry.find('</id>')
                    url = entry[id_start:id_end].strip()
                    
                    results.append({
                        'title': title,
                        'url': url,
                        'snippet': summary,
                        'source': 'arXiv'
                    })
            
            return results
            
        except Exception as e:
            print(f"  ⚠️ arXiv error: {e}")
            return []
    
    def harvest_topic(self, topic_data):
        """Harvest using multiple sources"""
        topic = topic_data["topic"]
        category = topic_data["category"]
        
        print(f"  🔍 Harvesting: {topic}")
        
        results = []
        
        # Try Wikipedia first (most reliable)
        print(f"    → Wikipedia...")
        wiki_results = self.search_wikipedia(topic)
        if wiki_results:
            results.extend(wiki_results)
            print(f"    ✅ Wikipedia: {len(wiki_results)} results")
        
        # Try arXiv for technical topics
        if len(results) < 2 and any(kw in category for kw in ['ai', 'neural', 'quantum', 'algorithm', 'ml']):
            print(f"    → arXiv...")
            arxiv_results = self.search_arxiv(topic)
            if arxiv_results:
                results.extend(arxiv_results)
                print(f"    ✅ arXiv: {len(arxiv_results)} results")
        
        if not results:
            print(f"  ❌ No results from any source")
            return None
        
        # Build EKM
        ekm_content = f"""# Knowledge Harvest: {topic}

**Category:** {category}
**Harvested:** {datetime.now().isoformat()}
**Authority:** 11.0
**Sources:** {', '.join(set(r['source'] for r in results))}

---

## Knowledge Summary

"""
        
        for i, result in enumerate(results[:3], 1):
            ekm_content += f"### {i}. {result['title']}\n\n"
            ekm_content += f"**Source:** {result['source']}\n\n"
            ekm_content += f"{result['snippet']}\n\n"
            
            # Fetch Wikipedia content if available
            if i == 1 and result['source'] == 'Wikipedia':
                print(f"    → Fetching full content...")
                content = self.fetch_wikipedia_content(result['title'])
                if content:
                    ekm_content += f"**Full Content:**\n\n{content}\n\n"
            
            ekm_content += f"**Reference:** {result['url']}\n\n"
            ekm_content += "---\n\n"
        
        # Save
        filename = f"ekm_{topic.replace(' ', '_')[:50]}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        output_file = RAW_OUTPUT / filename
        output_file.write_text(ekm_content, encoding='utf-8')
        
        print(f"  💾 Saved: {filename}")
        return str(output_file)
    
    def load_progress(self):
        if PROGRESS_FILE.exists():
            with open(PROGRESS_FILE, 'r') as f:
                return json.load(f)
        return {"completed": [], "failed": [], "last_id": 0}
    
    def save_progress(self, progress):
        with open(PROGRESS_FILE, 'w') as f:
            json.dump(progress, f, indent=2)
    
    def run(self, start_id=1, batch_size=50):
        print("=" * 80)
        print("🚀 IMPROVED AUTONOMOUS HARVESTER")
        print("=" * 80)
        print("Sources: Wikipedia + arXiv (most reliable)")
        print("Authority Level: 11.0")
        print("=" * 80)
        print()
        
        if not TARGETS_FILE.exists():
            print("❌ Targets file not found!")
            return
        
        with open(TARGETS_FILE, 'r') as f:
            mission = json.load(f)
        
        topics = mission["topics"]
        progress = self.load_progress()
        completed_ids = set(progress["completed"])
        
        pending = [t for t in topics if t["id"] >= start_id and t["id"] not in completed_ids][:batch_size]
        
        if not pending:
            print("✅ All topics completed!")
            return
        
        print(f"🎯 Processing {len(pending)} topics\n")
        
        success = 0
        failed = 0
        
        for i, topic_data in enumerate(pending, 1):
            print(f"[{i}/{len(pending)}] ID {topic_data['id']}:")
            
            try:
                result = self.harvest_topic(topic_data)
                
                if result:
                    progress["completed"].append(topic_data['id'])
                    progress["last_id"] = topic_data['id']
                    success += 1
                else:
                    progress["failed"].append(topic_data['id'])
                    failed += 1
                
                self.save_progress(progress)
                time.sleep(self.delay + random.uniform(0, 2))
                
            except Exception as e:
                print(f"  ❌ Critical error: {e}")
                progress["failed"].append(topic_data['id'])
                failed += 1
                self.save_progress(progress)
        
        print("\n" + "=" * 80)
        print("BATCH COMPLETE")
        print("=" * 80)
        print(f"Success: {success}/{len(pending)}")
        print(f"Failed: {failed}/{len(pending)}")
        print(f"Total Completed: {len(progress['completed'])}")
        print()
        print("🎯 Next: python process_and_organize_ekms.py")

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=1)
    parser.add_argument('--batch', type=int, default=50)
    args = parser.parse_args()
    
    harvester = ImprovedHarvester()
    harvester.run(start_id=args.start, batch_size=args.batch)

if __name__ == "__main__":
    main()
