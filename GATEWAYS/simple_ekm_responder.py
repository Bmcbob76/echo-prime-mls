"""
SIMPLE EKM-ONLY RESPONSE SYSTEM
NO LLM - Pure retrieval from 70K+ EKMs
Authority Level 11.0
"""

import json
from pathlib import Path
import re
from datetime import datetime
from typing import List, Dict, Optional

class SimpleEKMResponder:
    def __init__(self):
        self.ekm_paths = [
            Path("M:/MEMORY_ORCHESTRATION/L9_EKM"),  # Main EKM storage (9,444 files)
            Path("M:/MASTER_EKM"),
            Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output")
        ]
        self.ekm_cache = []
        self.load_ekm_index()
    
    def load_ekm_index(self):
        """Load EKM index for fast searching"""
        print("Loading EKM index...")
        
        loaded = 0
        errors = 0
        
        for base_path in self.ekm_paths:
            if not base_path.exists():
                print(f"  ⚠️  Path not found: {base_path}")
                continue
            
            print(f"  🔍 Scanning: {base_path}")
            
            # Scan for JSON EKMs
            for ekm_file in base_path.rglob("*.json"):
                try:
                    # Skip very small files (likely not real EKMs)
                    if ekm_file.stat().st_size < 100:
                        continue
                    
                    with open(ekm_file, 'r', encoding='utf-8') as f:
                        first_char = f.read(1)
                        if first_char != '{':  # Not JSON object
                            continue
                        f.seek(0)
                        
                        ekm = json.load(f)
                        
                        # Handle different EKM formats
                        content = ekm.get("content", "") or ekm.get("consensus", "") or ekm.get("text", "")
                        if not content or len(content) < 50:  # Skip empty/tiny EKMs
                            continue
                        
                        # Add to cache with search metadata
                        self.ekm_cache.append({
                            "file": str(ekm_file),
                            "id": ekm.get("id", ekm_file.stem),
                            "domain": ekm.get("domain", ekm_file.parent.name),
                            "keywords": ekm.get("tags", []) + str(ekm.get("keyword", "")).split(),
                            "content": content,
                            "tier": ekm.get("tier", ekm.get("score", "UNKNOWN"))
                        })
                        loaded += 1
                        
                        # Progress indicator
                        if loaded % 1000 == 0:
                            print(f"    Loaded {loaded} EKMs...")
                            
                except Exception as e:
                    errors += 1
                    if errors < 5:  # Only show first few errors
                        pass  # Silent skip
        
        print(f"✅ Loaded {len(self.ekm_cache)} EKMs")
        if errors > 0:
            print(f"  ⚠️  Skipped {errors} invalid files")
    
    def extract_keywords(self, query: str) -> List[str]:
        """Extract keywords from user query"""
        # Remove common words
        stop_words = {
            "what", "is", "how", "why", "when", "where", "who",
            "can", "could", "would", "should", "the", "a", "an",
            "to", "of", "in", "on", "at", "for", "with", "about",
            "tell", "me", "explain", "show", "find", "get", "do"
        }
        
        # Extract words
        words = re.findall(r'\b\w+\b', query.lower())
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        return keywords
    
    def score_ekm(self, ekm: Dict, keywords: List[str]) -> float:
        """Score EKM relevance to keywords"""
        score = 0.0
        
        # Check domain match (medium weight)
        for kw in keywords:
            if kw in ekm["domain"].lower():
                score += 5.0
        
        # Check keyword tags match (medium weight)
        ekm_keywords = [k.lower() for k in ekm["keywords"] if k]
        for kw in keywords:
            if kw in ekm_keywords:
                score += 5.0
        
        # Check content match (HIGH weight for these EKMs)
        content_lower = ekm["content"].lower()
        for kw in keywords:
            # Count occurrences
            count = content_lower.count(kw)
            if count > 0:
                score += min(count * 2.0, 15.0)  # More weight on content, cap at 15
        
        # Partial word matching (for technical terms)
        for kw in keywords:
            if len(kw) > 4:  # Only for longer keywords
                for word in content_lower.split()[:200]:  # Check first 200 words
                    if kw in word or word in kw:
                        score += 1.0
        
        return score
    
    def search_ekms(self, query: str, top_k: int = 3) -> List[Dict]:
        """Search EKMs and return top matches"""
        keywords = self.extract_keywords(query)
        
        if not keywords:
            return []
        
        print(f"🔍 Searching for: {', '.join(keywords)}")
        
        # Score all EKMs
        scored_ekms = []
        for ekm in self.ekm_cache:
            score = self.score_ekm(ekm, keywords)
            if score > 0:
                scored_ekms.append((score, ekm))
        
        # Sort by score and return top K
        scored_ekms.sort(reverse=True, key=lambda x: x[0])
        
        results = []
        for score, ekm in scored_ekms[:top_k]:
            results.append({
                "score": score,
                "domain": ekm["domain"],
                "content": ekm["content"],
                "tier": ekm["tier"],
                "file": ekm["file"]
            })
        
        return results
    
    def format_response(self, results: List[Dict]) -> str:
        """Format EKM results into response"""
        if not results:
            return "❌ No relevant EKMs found for this query."
        
        response = f"📚 Found {len(results)} relevant EKM(s):\n\n"
        
        for i, result in enumerate(results, 1):
            response += f"{'='*60}\n"
            response += f"🔹 Result {i} (Score: {result['score']:.1f}) - {result['domain']} [{result['tier']}]\n"
            response += f"{'='*60}\n"
            response += f"{result['content']}\n\n"
        
        return response
    
    def respond(self, query: str) -> str:
        """Main response function - NO LLM"""
        print(f"\n💬 Query: {query}")
        
        # Search EKMs
        results = self.search_ekms(query, top_k=3)
        
        # Format and return
        response = self.format_response(results)
        
        return response

def main():
    print("="*80)
    print("SIMPLE EKM-ONLY RESPONSE SYSTEM")
    print("No LLM - Pure retrieval from existing EKMs")
    print("Authority Level 11.0")
    print("="*80)
    
    # Initialize responder
    responder = SimpleEKMResponder()
    
    print("\n✅ Ready for queries!")
    print("Type 'exit' to quit\n")
    
    # Interactive loop
    while True:
        query = input("❓ Ask: ").strip()
        
        if not query:
            continue
        
        if query.lower() in ['exit', 'quit', 'q']:
            print("👋 Goodbye!")
            break
        
        # Get response
        response = responder.respond(query)
        print(f"\n{response}")

if __name__ == "__main__":
    main()
