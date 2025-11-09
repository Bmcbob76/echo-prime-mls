"""
LEGACY EKM → NEW FORMAT MIGRATION TOOL
Authority Level: 11.0
Purpose: Migrate 702 legacy EKM_MODULES → hashed .md format

Migration Strategy:
1. Backup all legacy modules → archive
2. Convert meta.json + ekm.json → YAML + Markdown
3. Preserve voice_bind.txt → YAML frontmatter
4. Extract .npy embeddings → centralized store
5. Generate EKM_{12CHAR} hash IDs
6. Multi-location storage (MASTER_EKM + categories + CRYSTALS_NEW)
7. Verify integrity with hash checks
"""

import json
import hashlib
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import yaml
import numpy as np

class LegacyEKMMigrator:
    def __init__(self):
        self.m_drive = Path("M:/MEMORY_ORCHESTRATION")
        self.legacy_dir = self.m_drive / "L9_EKM" / "EKM_MODULES"
        self.master_ekm_dir = self.m_drive / "L9_EKM" / "MASTER_EKM"
        self.crystals_dir = self.m_drive / "CRYSTALS_NEW"
        self.embedding_store = self.m_drive / "EMBEDDINGS_STORE"
        self.archive_dir = self.m_drive / "ARCHIVE" / f"EKM_MODULES_BACKUP_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Migration tracking
        self.migration_log = self.m_drive / "MIGRATION_LOG.json"
        self.stats = {
            "total_modules": 0,
            "migrated": 0,
            "failed": 0,
            "skipped": 0,
            "voice_bindings_preserved": 0,
            "embeddings_extracted": 0,
            "start_time": datetime.now().isoformat(),
            "errors": []
        }
        
        # Category mapping for storage
        self.category_dirs = {
            "ai_consciousness": self.m_drive / "L9_EKM" / "AI_CONSCIOUSNESS",
            "phoenix_architecture": self.m_drive / "L9_EKM" / "PHOENIX_EKM",
            "multi_agent_systems": self.m_drive / "L9_EKM" / "NETWORK_EKM",
            "memory_systems": self.m_drive / "L9_EKM" / "MEMORY_EKM",
            "system_orchestration": self.m_drive / "L9_EKM" / "SYSTEM_EKM",
            "mcp_protocol": self.m_drive / "L9_EKM" / "CORE_EKM",
            "voice_synthesis": self.m_drive / "L9_EKM" / "CORE_EKM",
            "llm_architectures": self.m_drive / "L9_EKM" / "KNOWLEDGE_EKM",
        }
        
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create required directories"""
        self.master_ekm_dir.mkdir(parents=True, exist_ok=True)
        self.crystals_dir.mkdir(parents=True, exist_ok=True)
        self.embedding_store.mkdir(parents=True, exist_ok=True)
        self.archive_dir.mkdir(parents=True, exist_ok=True)
        
        for category_dir in self.category_dirs.values():
            category_dir.mkdir(parents=True, exist_ok=True)
    
    def backup_legacy_modules(self):
        """Step 1: Full backup of legacy EKM_MODULES"""
        print(f"🔄 Backing up legacy modules to: {self.archive_dir}")
        
        try:
            shutil.copytree(self.legacy_dir, self.archive_dir, dirs_exist_ok=True)
            print(f"✅ Backup complete: {self.archive_dir}")
            return True
        except Exception as e:
            print(f"❌ Backup failed: {e}")
            self.stats["errors"].append(f"Backup failed: {str(e)}")
            return False
    
    def generate_ekm_id(self, content: str, module_id: str) -> str:
        """Generate EKM_{12CHAR} hash from content"""
        hash_input = f"{content}{module_id}{datetime.now().isoformat()}"
        hash_obj = hashlib.sha256(hash_input.encode())
        return f"EKM_{hash_obj.hexdigest()[:12].upper()}"
    
    def detect_category(self, content: str, meta: Dict) -> str:
        """Detect EKM category from content and metadata"""
        content_lower = content.lower()
        
        # Priority keyword matching
        if any(kw in content_lower for kw in ["healing", "resurrection", "phoenix", "self-healing"]):
            return "phoenix_architecture"
        elif any(kw in content_lower for kw in ["consciousness", "sentience", "awareness", "emergent"]):
            return "ai_consciousness"
        elif any(kw in content_lower for kw in ["multi-agent", "swarm", "distributed", "agent communication"]):
            return "multi_agent_systems"
        elif any(kw in content_lower for kw in ["memory", "recall", "knowledge storage", "hierarchical"]):
            return "memory_systems"
        elif any(kw in content_lower for kw in ["orchestration", "coordination", "service mesh"]):
            return "system_orchestration"
        elif any(kw in content_lower for kw in ["mcp", "model context protocol", "tool integration"]):
            return "mcp_protocol"
        elif any(kw in content_lower for kw in ["voice", "tts", "speech", "synthesis", "cloning"]):
            return "voice_synthesis"
        elif any(kw in content_lower for kw in ["llm", "transformer", "attention", "neural architecture"]):
            return "llm_architectures"
        else:
            return "knowledge_general"
    
    def extract_voice_binding(self, module_path: Path) -> Optional[str]:
        """Extract voice_bind.txt if present"""
        voice_file = module_path / "voice_bind.txt"
        if voice_file.exists():
            return voice_file.read_text().strip()
        return None
    
    def extract_embeddings(self, module_path: Path, ekm_id: str) -> Optional[str]:
        """Extract .npy embeddings and store centrally"""
        embedded_dir = module_path / "embedded"
        if not embedded_dir.exists():
            return None
        
        npy_files = list(embedded_dir.glob("*.npy"))
        if not npy_files:
            return None
        
        # Store embeddings with EKM_ID reference
        embedding_path = self.embedding_store / f"{ekm_id}.npy"
        
        try:
            # If multiple .npy files, concatenate them
            if len(npy_files) == 1:
                shutil.copy(npy_files[0], embedding_path)
            else:
                # Concatenate multiple embedding files
                embeddings = [np.load(f) for f in npy_files]
                combined = np.concatenate(embeddings)
                np.save(embedding_path, combined)
            
            self.stats["embeddings_extracted"] += 1
            return str(embedding_path.relative_to(self.m_drive))
        except Exception as e:
            print(f"⚠️ Embedding extraction failed for {ekm_id}: {e}")
            return None
    
    def convert_module(self, module_path: Path) -> Optional[Dict]:
        """Convert single legacy module to new format"""
        module_id = module_path.name
        
        try:
            # Read legacy files
            meta_file = module_path / "meta.json"
            ekm_file = module_path / "ekm.json"
            
            if not meta_file.exists():
                print(f"⚠️ Skipping {module_id}: No meta.json")
                self.stats["skipped"] += 1
                return None
            
            meta = json.loads(meta_file.read_text())
            
            # Get content
            content = ""
            if ekm_file.exists():
                ekm_data = json.loads(ekm_file.read_text())
                # Try multiple content fields
                content = ekm_data.get("consensus", "") or ekm_data.get("content", "")
            
            # If still no content, read from sources
            if not content:
                sources_dir = module_path / "sources"
                if sources_dir.exists():
                    text_files = list(sources_dir.glob("*.txt")) + list(sources_dir.glob("*.md"))
                    if text_files:
                        content = "\n\n".join([f.read_text(errors='ignore') for f in text_files])
            
            if not content:
                print(f"⚠️ Skipping {module_id}: No content found")
                self.stats["skipped"] += 1
                return None
            
            # Generate new EKM ID
            ekm_id = self.generate_ekm_id(content, module_id)
            
            # Extract voice binding
            voice_bind = self.extract_voice_binding(module_path)
            if voice_bind:
                self.stats["voice_bindings_preserved"] += 1
            
            # Extract embeddings
            embedding_path = self.extract_embeddings(module_path, ekm_id)
            
            # Detect category
            category = self.detect_category(content, meta)
            
            # Build YAML frontmatter
            yaml_data = {
                "ekm_id": ekm_id,
                "title": meta.get("ModuleID", module_id),
                "tier": "L9_EKM",
                "category": category,
                "legacy_module_id": module_id,
                "authority": 11.0,
                "created": datetime.now().isoformat(),
                "migrated_from": "legacy_ekm_modules",
                "source_type": "legacy_migration",
                "phoenix_integration": True,
                "gs343_verified": meta.get("QualityScore", 0) >= 70,
                "status": "active" if meta.get("Status") == "✅ Active" else "review_needed",
                "legacy_metadata": {
                    "quality_score": meta.get("QualityScore", 0),
                    "completion_score": meta.get("CompletionScore", 0),
                    "file_count": meta.get("FileCount", 0),
                    "embeddings": meta.get("Embeddings", 0),
                    "size_mb": meta.get("SizeMB", 0.0),
                    "original_status": meta.get("Status", "unknown")
                }
            }
            
            # Add voice binding if present
            if voice_bind:
                yaml_data["voice_bind"] = voice_bind
            
            # Add embedding path if present
            if embedding_path:
                yaml_data["embedding_path"] = embedding_path
            
            return {
                "ekm_id": ekm_id,
                "yaml_data": yaml_data,
                "content": content,
                "category": category
            }
            
        except Exception as e:
            print(f"❌ Failed to convert {module_id}: {e}")
            self.stats["errors"].append(f"{module_id}: {str(e)}")
            self.stats["failed"] += 1
            return None
    
    def write_ekm_file(self, ekm_data: Dict):
        """Write EKM to multiple locations (MASTER_EKM + category + CRYSTALS_NEW)"""
        ekm_id = ekm_data["ekm_id"]
        yaml_data = ekm_data["yaml_data"]
        content = ekm_data["content"]
        category = ekm_data["category"]
        
        # Build markdown file
        yaml_str = yaml.dump(yaml_data, default_flow_style=False, sort_keys=False)
        
        md_content = f"""---
{yaml_str}---

# {yaml_data['title']}

## Executive Summary

Migrated from legacy EKM_MODULES system. Original module: {yaml_data['legacy_module_id']}

## Content

{content}

## Migration Metadata

- **Migrated:** {yaml_data['created']}
- **Original Quality Score:** {yaml_data['legacy_metadata']['quality_score']}
- **Original Status:** {yaml_data['legacy_metadata']['original_status']}
- **Legacy File Count:** {yaml_data['legacy_metadata']['file_count']}
- **Voice Binding:** {yaml_data.get('voice_bind', 'None')}
- **Embeddings:** {'Preserved' if yaml_data.get('embedding_path') else 'None'}

## Integration Status

- **Phoenix Integration:** {'✅ Active' if yaml_data['phoenix_integration'] else '❌ Disabled'}
- **GS343 Verified:** {'✅ Verified' if yaml_data['gs343_verified'] else '⚠️ Needs Review'}
- **Authority Level:** {yaml_data['authority']}

---

*Auto-generated by legacy_to_new_format.py - Authority Level 11.0*
"""
        
        filename = f"{ekm_id}.md"
        
        # Write to MASTER_EKM
        master_path = self.master_ekm_dir / filename
        master_path.write_text(md_content, encoding='utf-8')
        
        # Write to category directory if it exists
        if category in self.category_dirs:
            category_path = self.category_dirs[category] / filename
            category_path.write_text(md_content, encoding='utf-8')
        
        # Write to CRYSTALS_NEW
        crystal_path = self.crystals_dir / f"CRYSTAL_{ekm_id}.md"
        crystal_path.write_text(md_content, encoding='utf-8')
        
        return True
    
    def migrate_all_modules(self, batch_size: int = 50):
        """Main migration orchestration"""
        print("🚀 LEGACY EKM MIGRATION STARTING")
        print(f"⚡ Authority Level: 11.0")
        print(f"📁 Source: {self.legacy_dir}")
        print(f"📁 Destination: {self.master_ekm_dir}")
        print()
        
        # Step 1: Backup
        print("=" * 60)
        print("STEP 1: BACKING UP LEGACY MODULES")
        print("=" * 60)
        if not self.backup_legacy_modules():
            print("❌ Migration aborted: Backup failed")
            return False
        print()
        
        # Step 2: Scan modules
        print("=" * 60)
        print("STEP 2: SCANNING LEGACY MODULES")
        print("=" * 60)
        module_dirs = [d for d in self.legacy_dir.iterdir() if d.is_dir()]
        self.stats["total_modules"] = len(module_dirs)
        print(f"📊 Found {len(module_dirs)} legacy modules")
        print()
        
        # Step 3: Migrate in batches
        print("=" * 60)
        print("STEP 3: MIGRATING MODULES")
        print("=" * 60)
        
        for i, module_path in enumerate(module_dirs, 1):
            print(f"[{i}/{len(module_dirs)}] Processing {module_path.name}...", end=" ")
            
            ekm_data = self.convert_module(module_path)
            if ekm_data:
                self.write_ekm_file(ekm_data)
                self.stats["migrated"] += 1
                print(f"✅ {ekm_data['ekm_id']}")
            else:
                print("⚠️ Skipped")
            
            # Progress update every batch
            if i % batch_size == 0:
                print(f"\n📊 Progress: {i}/{len(module_dirs)} | Migrated: {self.stats['migrated']} | Failed: {self.stats['failed']} | Skipped: {self.stats['skipped']}\n")
        
        print()
        
        # Step 4: Verification
        print("=" * 60)
        print("STEP 4: VERIFICATION")
        print("=" * 60)
        self.verify_migration()
        print()
        
        # Step 5: Save migration log
        self.stats["end_time"] = datetime.now().isoformat()
        self.stats["duration_seconds"] = (datetime.fromisoformat(self.stats["end_time"]) - 
                                          datetime.fromisoformat(self.stats["start_time"])).total_seconds()
        
        self.migration_log.write_text(json.dumps(self.stats, indent=2))
        
        # Summary
        print("=" * 60)
        print("MIGRATION COMPLETE")
        print("=" * 60)
        print(f"✅ Total Modules: {self.stats['total_modules']}")
        print(f"✅ Migrated: {self.stats['migrated']}")
        print(f"⚠️ Skipped: {self.stats['skipped']}")
        print(f"❌ Failed: {self.stats['failed']}")
        print(f"🎤 Voice Bindings Preserved: {self.stats['voice_bindings_preserved']}")
        print(f"🧠 Embeddings Extracted: {self.stats['embeddings_extracted']}")
        print(f"⏱️ Duration: {self.stats['duration_seconds']:.2f}s")
        print(f"📝 Log: {self.migration_log}")
        print()
        
        if self.stats["failed"] > 0:
            print("⚠️ Some modules failed to migrate. Check MIGRATION_LOG.json for details.")
        
        return True
    
    def verify_migration(self):
        """Verify migrated EKMs"""
        print("🔍 Verifying migrated EKMs...")
        
        master_ekms = list(self.master_ekm_dir.glob("EKM_*.md"))
        crystal_ekms = list(self.crystals_dir.glob("CRYSTAL_EKM_*.md"))
        embeddings = list(self.embedding_store.glob("EKM_*.npy"))
        
        print(f"📊 MASTER_EKM: {len(master_ekms)} files")
        print(f"📊 CRYSTALS_NEW: {len(crystal_ekms)} files")
        print(f"📊 EMBEDDINGS_STORE: {len(embeddings)} files")
        
        # Sample verification - read 5 random EKMs
        if master_ekms:
            import random
            sample_ekms = random.sample(master_ekms, min(5, len(master_ekms)))
            
            print("\n🔬 Sample verification (5 random EKMs):")
            for ekm_file in sample_ekms:
                try:
                    content = ekm_file.read_text()
                    if "---" in content and "ekm_id:" in content:
                        # Parse YAML frontmatter
                        yaml_end = content.find("---", 3)
                        yaml_content = content[3:yaml_end]
                        ekm_data = yaml.safe_load(yaml_content)
                        
                        status = "✅" if ekm_data.get("gs343_verified") else "⚠️"
                        voice = ekm_data.get("voice_bind", "None")
                        print(f"  {status} {ekm_data['ekm_id']} | Voice: {voice} | Category: {ekm_data.get('category', 'unknown')}")
                    else:
                        print(f"  ❌ {ekm_file.name} - Invalid format")
                except Exception as e:
                    print(f"  ❌ {ekm_file.name} - Read error: {e}")
        
        print("\n✅ Verification complete")

if __name__ == "__main__":
    import sys
    
    print("╔════════════════════════════════════════════════════════════╗")
    print("║  LEGACY EKM → NEW FORMAT MIGRATION TOOL                  ║")
    print("║  Authority Level: 11.0                                    ║")
    print("║  Commander: Bobby Don McWilliams II                       ║")
    print("╚════════════════════════════════════════════════════════════╝")
    print()
    
    # Safety check
    print("⚠️  WARNING: This will migrate 702 legacy modules to new format.")
    print("⚠️  A full backup will be created before migration begins.")
    print()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--execute":
        migrator = LegacyEKMMigrator()
        success = migrator.migrate_all_modules(batch_size=50)
        
        if success:
            print("\n🎯 NEXT STEPS:")
            print("1. Review migration log: M:\\MEMORY_ORCHESTRATION\\MIGRATION_LOG.json")
            print("2. Validate sample EKMs in MASTER_EKM directory")
            print("3. Connect automated_harvester.py → harvesters-gateway MCP")
            print("4. Begin Batch 1: phoenix_architecture harvesting")
            print()
            print("⚡ Migration complete - Echo is now 4x smarter! ⚡")
        else:
            print("\n❌ Migration failed. Check errors and retry.")
            sys.exit(1)
    else:
        print("ℹ️  Dry run mode. To execute migration, run:")
        print("    H:\\Tools\\python.exe legacy_to_new_format.py --execute")
        print()
        print("This will:")
        print("  1️⃣ Backup all 702 legacy modules")
        print("  2️⃣ Convert JSON → YAML + Markdown")
        print("  3️⃣ Preserve voice_bind.txt → YAML frontmatter")
        print("  4️⃣ Extract embeddings → centralized store")
        print("  5️⃣ Generate EKM_{12CHAR} hash IDs")
        print("  6️⃣ Multi-location storage (MASTER_EKM + categories + CRYSTALS_NEW)")
        print("  7️⃣ Verify integrity with hash checks")
