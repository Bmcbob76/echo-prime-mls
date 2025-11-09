# GATEWAY STARTUP SCRIPT
# Commander Bobby Don McWilliams II - Authority 11.0
# Starts all HTTP Gateway servers in background

$PYTHON = "H:\Tools\python.exe"
$GATEWAY_ROOT = "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS"

Write-Host "⚡ STARTING ALL GATEWAY SERVERS" -ForegroundColor Cyan
Write-Host "=" * 60

$gateways = @(
    @{Name="CRYSTAL_MEMORY_HUB"; Port=9400; Script="crystal_memory_hub_http.py"},
    @{Name="WINDOWS_OPERATIONS"; Port=9401; Script="windows_operations_http.py"},
    @{Name="VOICE_SYSTEM_HUB"; Port=9402; Script="voice_system_hub_http.py"},
    @{Name="MASTER_ORCHESTRATOR_HUB"; Port=9403; Script="master_orchestrator_http.py"},
    @{Name="EPCP3O_AGENT"; Port=9404; Script="epcp3o_agent_http.py"},
    @{Name="HEALING_ORCHESTRATOR"; Port=9405; Script="healing_orchestrator_http.py"},
    @{Name="NETWORK_GUARDIAN"; Port=9406; Script="network_guardian_http.py"},
    @{Name="DEVELOPER_GATEWAY"; Port=9407; Script="developer_gateway_http.py"},
    @{Name="DESKTOP_COMMANDER"; Port=9408; Script="desktop_commander_http.py"},
    @{Name="TRAINERS_GATEWAY"; Port=9410; Script="trainers_gateway_http.py"},
    @{Name="HARVESTERS_GATEWAY"; Port=9411; Script="harvesters_gateway_http.py"},
    @{Name="UNIFIED_MCP_MASTER"; Port=9412; Script="unified_mcp_master_http.py"},
    @{Name="MEMORY_ORCHESTRATION_SERVER"; Port=9413; Script="memory_orchestration_http.py"},
    @{Name="GS343_GATEWAY"; Port=9414; Script="gs343_gateway_http.py"},
    @{Name="VSCODE_GATEWAY"; Port=9415; Script="vscode_gateway_http.py"},
    @{Name="OCR_SCREEN"; Port=9416; Script="ocr_screen_http.py"}
)

foreach ($gw in $gateways) {
    $scriptPath = Join-Path "$GATEWAY_ROOT\$($gw.Name)" $gw.Script
    
    if (Test-Path $scriptPath) {
        Write-Host "✅ Starting $($gw.Name) on port $($gw.Port)..." -ForegroundColor Green
        
        # Pass port as command-line argument: python script.py 9400
        Start-Process -FilePath $PYTHON `
                      -ArgumentList "$scriptPath $($gw.Port)" `
                      -WorkingDirectory "$GATEWAY_ROOT\$($gw.Name)" `
                      -WindowStyle Minimized
        Start-Sleep -Milliseconds 500
    } else {
        Write-Host "❌ NOT FOUND: $scriptPath" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "🎯 All gateways launched!" -ForegroundColor Cyan
Write-Host "   Use 'netstat -ano | findstr :940' to verify"
