# COPILOT MCP BRIDGE - PowerShell Launcher
# Commander Bobby Don McWilliams II - Authority 11.0

$Host.UI.RawUI.WindowTitle = "Copilot MCP Bridge - Authority 11.0"

function Show-Banner {
    Write-Host ""
    Write-Host "========================================================" -ForegroundColor Cyan
    Write-Host "   COPILOT MCP BRIDGE - GATEWAY LAUNCHER" -ForegroundColor Yellow
    Write-Host "   Authority Level: 11.0" -ForegroundColor Green
    Write-Host "========================================================" -ForegroundColor Cyan
    Write-Host ""
}

function Show-Menu {
    Write-Host ""
    Write-Host "Select an option:" -ForegroundColor White
    Write-Host ""
    Write-Host "  [1] Setup/Configure Bridge" -ForegroundColor Green
    Write-Host "  [2] Check Bridge Status" -ForegroundColor Cyan
    Write-Host "  [3] Verify Installation" -ForegroundColor Cyan
    Write-Host "  [4] Launch Ultimate Sensory Server" -ForegroundColor Magenta
    Write-Host "  [5] Launch Unified MCP Master" -ForegroundColor Magenta
    Write-Host "  [6] Launch Windows Gateway" -ForegroundColor Magenta
    Write-Host "  [7] Launch All Core Servers" -ForegroundColor Yellow
    Write-Host "  [8] View Documentation" -ForegroundColor Blue
    Write-Host "  [9] List All Configured Servers" -ForegroundColor Cyan
    Write-Host "  [0] Exit" -ForegroundColor Red
    Write-Host ""
}

function Run-Setup {
    Write-Host ""
    Write-Host "🌉 Running Copilot MCP Bridge setup..." -ForegroundColor Yellow
    python setup_copilot_bridge.py
    Read-Host "Press Enter to continue"
}

function Check-Status {
    Write-Host ""
    Write-Host "📊 Checking bridge status..." -ForegroundColor Cyan
    python setup_copilot_bridge.py status
    Read-Host "Press Enter to continue"
}

function Verify-Installation {
    Write-Host ""
    Write-Host "🔍 Verifying installation..." -ForegroundColor Cyan
    python setup_copilot_bridge.py verify
    Read-Host "Press Enter to continue"
}

function Launch-SensoryServer {
    Write-Host ""
    Write-Host "🎭 Launching Ultimate Sensory Server..." -ForegroundColor Magenta
    Write-Host "   (Press Ctrl+C to stop)" -ForegroundColor Yellow
    Write-Host ""
    python ultimate_sensory_server.py
}

function Launch-MCPMaster {
    Write-Host ""
    Write-Host "🎯 Launching Unified MCP Master..." -ForegroundColor Magenta
    Write-Host "   (Press Ctrl+C to stop)" -ForegroundColor Yellow
    Write-Host ""
    python UNIFIED_MCP_MASTER\unified_mcp_master_mcp.py
}

function Launch-WindowsGateway {
    Write-Host ""
    Write-Host "🪟 Launching Windows Gateway..." -ForegroundColor Magenta
    Write-Host "   (Press Ctrl+C to stop)" -ForegroundColor Yellow
    Write-Host ""
    python WINDOWS_GATEWAY\windows_gateway_mcp.py
}

function Launch-AllServers {
    Write-Host ""
    Write-Host "🚀 Launching all core servers..." -ForegroundColor Yellow
    Write-Host "   Opening in separate windows..." -ForegroundColor Cyan
    Write-Host ""
    
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; Write-Host '🎭 Ultimate Sensory Server' -ForegroundColor Magenta; python ultimate_sensory_server.py"
    Start-Sleep -Milliseconds 500
    
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; Write-Host '🎯 Unified MCP Master' -ForegroundColor Cyan; python UNIFIED_MCP_MASTER\unified_mcp_master_mcp.py"
    Start-Sleep -Milliseconds 500
    
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; Write-Host '🪟 Windows Gateway' -ForegroundColor Yellow; python WINDOWS_GATEWAY\windows_gateway_mcp.py"
    
    Write-Host ""
    Write-Host "✅ Core servers launched!" -ForegroundColor Green
    Read-Host "Press Enter to continue"
}

function Show-Documentation {
    Write-Host ""
    Write-Host "📚 Opening documentation..." -ForegroundColor Blue
    Start-Process "COPILOT_MCP_BRIDGE_README.md"
    Start-Process "QUICK_START.md"
    Start-Process "INSTALLATION_SUMMARY.md"
    Write-Host "✅ Documentation opened in default editor" -ForegroundColor Green
    Start-Sleep -Seconds 2
}

function List-AllServers {
    Write-Host ""
    Write-Host "📡 Configured Gateway Servers:" -ForegroundColor Cyan
    Write-Host ""
    
    $config = Get-Content "copilot_mcp_bridge_config.json" | ConvertFrom-Json
    $servers = $config.mcpServers
    
    $count = 1
    foreach ($serverName in $servers.PSObject.Properties.Name) {
        $server = $servers.$serverName
        Write-Host "  [$count] $serverName" -ForegroundColor Yellow
        Write-Host "      └─ $($server.description)" -ForegroundColor Gray
        $count++
    }
    
    Write-Host ""
    Write-Host "Total: $($servers.PSObject.Properties.Count) servers configured" -ForegroundColor Green
    Read-Host "Press Enter to continue"
}

# Main execution loop
Set-Location -Path "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION\GATEWAYS"

while ($true) {
    Clear-Host
    Show-Banner
    Show-Menu
    
    $choice = Read-Host "Enter choice (0-9)"
    
    switch ($choice) {
        "1" { Run-Setup }
        "2" { Check-Status }
        "3" { Verify-Installation }
        "4" { Launch-SensoryServer }
        "5" { Launch-MCPMaster }
        "6" { Launch-WindowsGateway }
        "7" { Launch-AllServers }
        "8" { Show-Documentation }
        "9" { List-AllServers }
        "0" {
            Write-Host ""
            Write-Host "👋 Exiting Copilot MCP Bridge Launcher" -ForegroundColor Yellow
            Write-Host ""
            exit
        }
        default {
            Write-Host ""
            Write-Host "❌ Invalid choice. Please try again." -ForegroundColor Red
            Start-Sleep -Seconds 2
        }
    }
}
