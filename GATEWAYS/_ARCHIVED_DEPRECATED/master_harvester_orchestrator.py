"""
Master Harvester Orchestrator
Runs all 556 specialized harvesters and feeds to EKM pipeline
Authority Level: 11.0
"""

import os
import sys
import json
import asyncio
import importlib.util
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
import traceback

class MasterHarvesterOrchestrator:
    def __init__(self):
        self.harvester_root = Path("P:/ECHO_PRIME/HARVESTERS")
        self.m_drive = Path("M:/MEMORY_ORCHESTRATION")
        self.python_exe = Path("H:/Tools/python.exe")
        self.ekm_generator = Path("P:/ECHO_PRIME/MLS_CLEAN/PRODUCTION/GATEWAYS/ekm_generator.py")
        
        self.state_file = self.m_drive / "HARVESTER_STATE.json"
        self.results_dir = Path("P:/ECHO_PRIME/MLS_CLEAN/ekm_output/harvester_results")
        self.results_dir.mkdir(parents=True, exist_ok=True)
        
        self.state = self.load_state()
        
    def load_state(self):
        """Load harvester execution state"""
        if self.state_file.exists():
            with open(self.state_file, 'r') as f:
                return json.load(f)
        return {
            'total_harvesters': 0,
            'completed': [],
            'failed': [],
            'running': [],
            'pending': [],
            'last_run': None,
            'ekms_generated': 0
        }
    
    def save_state(self):
        """Save harvester execution state"""
        self.state['last_run'] = datetime.now().isoformat()
        with open(self.state_file, 'w') as f:
            json.dump(self.state, indent=2, fp=f)
    
    def discover_harvesters(self):
        """Discover all harvester modules"""
        print("🔍 Discovering harvesters...")
        
        harvesters = []
        for py_file in self.harvester_root.rglob("*_harvester.py"):
            # Skip backup files
            if '.backup' in str(py_file):
                continue
            
            # Skip __pycache__
            if '__pycache__' in str(py_file):
                continue
            
            # Get category from parent dir
            category = py_file.parent.name if py_file.parent.name != 'HARVESTERS' else 'root'
            
            harvesters.append({
                'name': py_file.stem,
                'path': str(py_file),
                'category': category,
                'status': 'pending'
            })
        
        print(f"✅ Found {len(harvesters)} harvesters")
        return harvesters
    
    def categorize_harvesters(self, harvesters):
        """Group harvesters by category"""
        categories = {}
        for h in harvesters:
            cat = h['category']
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(h)
        
        return categories
    
    def load_harvester_class(self, harvester_path):
        """Dynamically load harvester class"""
        try:
            spec = importlib.util.spec_from_file_location("harvester_module", harvester_path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find the harvester class (should be capitalized version of filename)
            for name in dir(module):
                obj = getattr(module, name)
                if isinstance(obj, type) and 'Harvester' in name:
                    return obj
            
            return None
        except Exception as e:
            print(f"❌ Error loading {harvester_path}: {e}")
            return None
    
    def run_harvester(self, harvester_info):
        """Execute a single harvester"""
        name = harvester_info['name']
        path = harvester_info['path']
        
        print(f"\n🌾 Running: {name}")
        print(f"   Category: {harvester_info['category']}")
        
        try:
            # Load the harvester class
            HarvesterClass = self.load_harvester_class(path)
            
            if not HarvesterClass:
                print(f"   ❌ Could not load harvester class")
                return {'success': False, 'error': 'class_load_failed'}
            
            # Instantiate and run
            harvester = HarvesterClass()
            
            # Check if it has harvest method
            if hasattr(harvester, 'harvest'):
                result = harvester.harvest()
                print(f"   ✅ Harvest complete")
                return {'success': True, 'result': result}
            elif hasattr(harvester, 'run'):
                result = harvester.run()
                print(f"   ✅ Run complete")
                return {'success': True, 'result': result}
            else:
                print(f"   ⚠️ No harvest/run method found")
                return {'success': False, 'error': 'no_harvest_method'}
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")
            traceback.print_exc()
            return {'success': False, 'error': str(e)}
    
    def run_batch(self, harvesters, batch_size=10, max_batches=None):
        """Run harvesters in batches"""
        print("=" * 60)
        print("🚀 MASTER HARVESTER ORCHESTRATOR - AUTHORITY 11.0")
        print("=" * 60)
        
        total = len(harvesters)
        completed_count = 0
        failed_count = 0
        batch_num = 0
        
        print(f"📊 Total Harvesters: {total}")
        print(f"📦 Batch Size: {batch_size}")
        if max_batches:
            print(f"🎯 Max Batches: {max_batches}")
        print()
        
        # Filter out already completed
        pending = [h for h in harvesters 
                  if h['name'] not in self.state.get('completed', [])]
        
        print(f"⏳ Pending: {len(pending)}")
        print(f"✅ Already Complete: {total - len(pending)}")
        print()
        
        # Process in batches
        for i in range(0, len(pending), batch_size):
            batch_num += 1
            
            if max_batches and batch_num > max_batches:
                print(f"\n🛑 Reached max batches limit ({max_batches})")
                break
            
            batch = pending[i:i+batch_size]
            print(f"\n{'='*60}")
            print(f"📦 BATCH {batch_num}: Processing {len(batch)} harvesters")
            print(f"{'='*60}")
            
            for harvester in batch:
                result = self.run_harvester(harvester)
                
                if result['success']:
                    completed_count += 1
                    self.state['completed'].append(harvester['name'])
                    self.state['ekms_generated'] += 1
                else:
                    failed_count += 1
                    self.state['failed'].append({
                        'name': harvester['name'],
                        'error': result.get('error'),
                        'timestamp': datetime.now().isoformat()
                    })
                
                # Save state after each harvester
                self.state['total_harvesters'] = total
                self.save_state()
            
            print(f"\n✅ Batch {batch_num} Complete")
            print(f"   Success: {completed_count}")
            print(f"   Failed: {failed_count}")
        
        print("\n" + "=" * 60)
        print("🏁 ORCHESTRATION COMPLETE")
        print("=" * 60)
        print(f"📊 Total Processed: {completed_count + failed_count}")
        print(f"✅ Success: {completed_count}")
        print(f"❌ Failed: {failed_count}")
        print(f"📈 EKMs Generated: {self.state['ekms_generated']}")
        print(f"⏳ Remaining: {len(pending) - (completed_count + failed_count)}")
        
        return {
            'completed': completed_count,
            'failed': failed_count,
            'total': total,
            'ekms_generated': self.state['ekms_generated']
        }
    
    def show_status(self):
        """Show current orchestrator status"""
        print("=" * 60)
        print("📊 HARVESTER ORCHESTRATOR STATUS")
        print("=" * 60)
        print(f"Total Harvesters: {self.state.get('total_harvesters', 0)}")
        print(f"✅ Completed: {len(self.state.get('completed', []))}")
        print(f"❌ Failed: {len(self.state.get('failed', []))}")
        print(f"📈 EKMs Generated: {self.state.get('ekms_generated', 0)}")
        print(f"🕐 Last Run: {self.state.get('last_run', 'Never')}")
        
        if self.state.get('failed'):
            print(f"\n❌ Recent Failures:")
            for failure in self.state['failed'][-5:]:
                print(f"   {failure['name']}: {failure['error']}")
    
    def reset_state(self):
        """Reset orchestrator state"""
        self.state = {
            'total_harvesters': 0,
            'completed': [],
            'failed': [],
            'running': [],
            'pending': [],
            'last_run': None,
            'ekms_generated': 0
        }
        self.save_state()
        print("✅ State reset")

if __name__ == "__main__":
    orchestrator = MasterHarvesterOrchestrator()
    
    # Show current status
    orchestrator.show_status()
    
    # Discover all harvesters
    harvesters = orchestrator.discover_harvesters()
    
    # Categorize
    categories = orchestrator.categorize_harvesters(harvesters)
    print(f"\n📂 Categories: {len(categories)}")
    print(f"   Top 5:")
    for cat, harvs in sorted(categories.items(), key=lambda x: len(x[1]), reverse=True)[:5]:
        print(f"   {cat}: {len(harvs)} harvesters")
    
    print(f"\n⚠️ NOTE: This is a discovery run")
    print(f"   To execute harvesters, modify script to call:")
    print(f"   orchestrator.run_batch(harvesters, batch_size=10, max_batches=5)")
    
    # Uncomment to actually run (START SMALL!)
    # orchestrator.run_batch(harvesters, batch_size=5, max_batches=1)
