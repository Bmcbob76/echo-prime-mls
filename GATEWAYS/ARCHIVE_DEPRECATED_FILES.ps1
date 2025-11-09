# ARCHIVE DEPRECATED FILES - PowerShell Script
# Commander Bobby Don McWilliams II - Authority Level 11.0
# Run this to clean up GATEWAYS directory

$GATEWAYS = "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS"
$ARCHIVE = "$GATEWAYS\_ARCHIVED_DEPRECATED"

Write-Host "════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "🗂️  ARCHIVING DEPRECATED FILES" -ForegroundColor Yellow
Write-Host "════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""

# Ensure archive directory exists
if (!(Test-Path $ARCHIVE)) {
    New-Item -Path $ARCHIVE -ItemType Directory -Force | Out-Null
    Write-Host "✅ Created archive directory: $ARCHIVE" -ForegroundColor Green
}

# Function to archive file
function Archive-File {
    param([string]$filename)
    $source = Join-Path $GATEWAYS $filename
    if (Test-Path $source) {
        Move-Item $source $ARCHIVE -Force
        Write-Host "  ✅ Archived: $filename" -ForegroundColor Green
        return 1
    } else {
        Write-Host "  ⚠️  Not found: $filename" -ForegroundColor Yellow
        return 0
    }
}

$archived = 0

Write-Host "📦 ARCHIVING DEPRECATED PYTHON FILES..." -ForegroundColor Cyan
Write-Host ""

# OLD HARVESTERS (9 files)
Write-Host "🌾 Old Harvesters:" -ForegroundColor Yellow
$archived += Archive-File "automated_harvester_mcp.py"
$archived += Archive-File "autonomous_harvest_pipeline.py"
$archived += Archive-File "fully_autonomous_harvester.py"
$archived += Archive-File "dual_gpu_foundation_harvester.py"
$archived += Archive-File "gpu2_large_batch.py"
$archived += Archive-File "gpu2_migrate_batch.py"
$archived += Archive-File "gpu2_web_harvest_pipeline.py"
$archived += Archive-File "gs343_harvest_controller.py"
$archived += Archive-File "master_harvester_orchestrator.py"

# ORGANIZATION (6 files)
Write-Host ""
Write-Host "🗂️  Organization Scripts:" -ForegroundColor Yellow
$archived += Archive-File "autonomous_orchestrator.py"
$archived += Archive-File "autonomous_organizer.py"
$archived += Archive-File "process_and_organize_ekms.py"
$archived += Archive-File "process_harvested_ekms.py"
$archived += Archive-File "setup_organized_structure.py"
$archived += Archive-File "legacy_to_new_format.py"

# MIGRATION (4 files)
Write-Host ""
Write-Host "🔄 Migration Scripts:" -ForegroundColor Yellow
$archived += Archive-File "migrate_master_ekm.py"
$archived += Archive-File "migrate_master_simple.py"
$archived += Archive-File "mass_patcher.py"
$archived += Archive-File "rebuild_search_index.py"

# WINDOWS API DUPLICATES (5 files - keep WINDOWS_API_WORKING.py)
Write-Host ""
Write-Host "🖥️  Windows API Duplicates:" -ForegroundColor Yellow
$archived += Archive-File "WINDOWS_API_COMPLETE.py"
$archived += Archive-File "WINDOWS_API_GENERATOR.py"
$archived += Archive-File "WINDOWS_API_LAUNCHER.py"
$archived += Archive-File "WINDOWS_API_MASTER_LAUNCHER.py"
$archived += Archive-File "WINDOWS_API_ULTIMATE_COMPLETE.py"

# MANUAL TOOLS (7 files)
Write-Host ""
Write-Host "🔧 Manual/Specialized Tools:" -ForegroundColor Yellow
$archived += Archive-File "generate_1000_targets.py"
$archived += Archive-File "generate_massive_queue.py"
$archived += Archive-File "harvest_targeting.py"
$archived += Archive-File "foundation_harvester_config.py"
$archived += Archive-File "comprehensive_topic_generator.py"
$archived += Archive-File "ekm_generator.py"
$archived += Archive-File "demo_gateway_integration.py"

# BATCH FILES
Write-Host ""
Write-Host "📋 ARCHIVING DEPRECATED BATCH FILES..." -ForegroundColor Cyan
Write-Host ""

# OLD HARVESTER BATCH FILES
Write-Host "🌾 Old Harvester Launchers:" -ForegroundColor Yellow
$archived += Archive-File "START_HARVESTING.bat"
$archived += Archive-File "START_FOUNDATION_HARVEST.bat"
$archived += Archive-File "START_FOUNDATION_WIKI_HARVEST.bat"
$archived += Archive-File "MASTER_HARVEST_LAUNCHER.bat"
$archived += Archive-File "run_continuous_harvest.bat"

# REPLACED BY MLS
Write-Host ""
Write-Host "✅ Replaced by MLS:" -ForegroundColor Yellow
$archived += Archive-File "START_HARVEST_WITH_MONITOR.bat"
$archived += Archive-File "START_10M_HARVESTER.bat"
$archived += Archive-File "launch_echo_shell.bat"

# SETUP/INSTALL BATCH FILES
Write-Host ""
Write-Host "⚙️  Setup/Install Scripts:" -ForegroundColor Yellow
$archived += Archive-File "INSTALL_EMBEDDING_DEPS.bat"
$archived += Archive-File "install_vllm_wsl2.bat"
$archived += Archive-File "reinstall_wsl2_ubuntu.bat"
$archived += Archive-File "fix_wsl2.bat"

# TEST BATCH FILES
Write-Host ""
Write-Host "🧪 Test Scripts:" -ForegroundColor Yellow
$archived += Archive-File "TEST_EKM_RESPONDER.bat"

# REDUNDANT VLLM
Write-Host ""
Write-Host "🔀 Redundant vLLM Scripts:" -ForegroundColor Yellow
$archived += Archive-File "start_vllm_docker.bat"
$archived += Archive-File "start_vllm_swarm_wsl.bat"

Write-Host ""
Write-Host "════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "📊 ARCHIVING COMPLETE" -ForegroundColor Green
Write-Host "════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host ""
Write-Host "  ✅ Files Archived: $archived" -ForegroundColor Green
Write-Host "  📁 Archive Location: $ARCHIVE" -ForegroundColor Cyan
Write-Host ""
Write-Host "Files still in GATEWAYS directory:" -ForegroundColor Yellow
Write-Host "  ✅ 8 Active Python files (integrated in MLS)" -ForegroundColor Green
Write-Host "  ✅ 12 Utility/Template files" -ForegroundColor Green
Write-Host "  ✅ 4 Keep batch files (manual/specialized)" -ForegroundColor Green
Write-Host "  ✅ validate_gateway_config.py" -ForegroundColor Green
Write-Host "  ✅ WINDOWS_API_WORKING.py (now in MLS)" -ForegroundColor Green
Write-Host "  ✅ gateway_dashboard.py (now in MLS)" -ForegroundColor Green
Write-Host "  ✅ gpu_inference_server.py (now in MLS)" -ForegroundColor Green
Write-Host ""
Write-Host "════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
Write-Host "🎖️  Authority Level 11.0 - Commander Bobby Don McWilliams II" -ForegroundColor Yellow
Write-Host "════════════════════════════════════════════════════════════════════" -ForegroundColor Cyan
