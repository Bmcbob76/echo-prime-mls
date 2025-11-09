# 🔥 ULTIMATE MLS LAUNCHER - VALIDATION SCRIPT
# Authority Level 11.0 - Commander Bobby Don McWilliams II
# Tests all fixes applied by GS343 + Sovereign Orchestration

Write-Host "`n=====================================================================" -ForegroundColor Cyan
Write-Host "🔥 VALIDATING ULTIMATE MLS LAUNCHER FIX" -ForegroundColor Green
Write-Host "=====================================================================" -ForegroundColor Cyan

# Kill any existing python processes
Write-Host "`n🛑 Killing existing Python processes..." -ForegroundColor Yellow
Get-Process -Name "python","pythonw" -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

# Start the launcher
Write-Host "`n🚀 Starting ULTIMATE_MLS_LAUNCHER.py..." -ForegroundColor Green
$launcherPath = "P:\ECHO_PRIME\MLS_CLEAN\PRODUCTION"
$pythonExe = "H:\Tools\python.exe"

cd $launcherPath
$process = Start-Process -FilePath $pythonExe -ArgumentList "ULTIMATE_MLS_LAUNCHER.py" -PassThru -WindowStyle Normal

Write-Host "✅ Launcher started with PID: $($process.Id)" -ForegroundColor Green
Write-Host "⏱️  Waiting 10 seconds for systems to initialize..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Check if process is still alive
Write-Host "`n🔍 Checking if launcher process is still running..." -ForegroundColor Cyan
$stillRunning = Get-Process -Id $process.Id -ErrorAction SilentlyContinue
if ($stillRunning) {
    Write-Host "✅ SUCCESS: Launcher process STILL ALIVE (PID: $($process.Id))" -ForegroundColor Green
} else {
    Write-Host "❌ FAIL: Launcher process DIED!" -ForegroundColor Red
    Write-Host "   Check logs at: $launcherPath\logs\" -ForegroundColor Yellow
    exit 1
}

# Check dashboard port 9000
Write-Host "`n🔍 Checking if dashboard is online (port 9000)..." -ForegroundColor Cyan
$dashboardCheck = netstat -ano | findstr ":9000"
if ($dashboardCheck) {
    Write-Host "✅ SUCCESS: Dashboard LISTENING on port 9000" -ForegroundColor Green
    Write-Host "   $dashboardCheck" -ForegroundColor Gray
} else {
    Write-Host "⚠️  WARNING: Dashboard NOT listening on port 9000 yet" -ForegroundColor Yellow
    Write-Host "   This may be normal if dashboard is still starting..." -ForegroundColor Gray
}

# Try to hit the dashboard API
Write-Host "`n🔍 Testing dashboard API endpoint..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:9000/api/status" -TimeoutSec 5 -ErrorAction Stop
    if ($response.StatusCode -eq 200) {
        Write-Host "✅ SUCCESS: Dashboard API responded with 200 OK" -ForegroundColor Green
        
        # Parse JSON response
        $status = $response.Content | ConvertFrom-Json
        Write-Host "`n📊 METRICS:" -ForegroundColor Cyan
        Write-Host "   Servers Discovered: $($status.metrics.servers_discovered)" -ForegroundColor White
        Write-Host "   Servers Launched: $($status.metrics.servers_launched)" -ForegroundColor White
        Write-Host "   Servers Failed: $($status.metrics.servers_failed)" -ForegroundColor White
        Write-Host "   Auto-Heals: $($status.metrics.auto_heals)" -ForegroundColor White
    }
} catch {
    Write-Host "⚠️  WARNING: Dashboard API not responding yet: $($_.Exception.Message)" -ForegroundColor Yellow
}

# Check for any server processes launched
Write-Host "`n🔍 Checking for launched server processes..." -ForegroundColor Cyan
$serverProcesses = Get-Process -Name "python","pythonw" -ErrorAction SilentlyContinue | Where-Object { $_.Id -ne $process.Id }
if ($serverProcesses) {
    Write-Host "✅ SUCCESS: Found $($serverProcesses.Count) server processes running" -ForegroundColor Green
    $serverProcesses | ForEach-Object {
        Write-Host "   - PID $($_.Id): $($_.ProcessName)" -ForegroundColor Gray
    }
} else {
    Write-Host "⚠️  WARNING: No server processes detected yet" -ForegroundColor Yellow
    Write-Host "   Servers may still be starting..." -ForegroundColor Gray
}

# Check common server ports
Write-Host "`n🔍 Checking common server ports..." -ForegroundColor Cyan
$commonPorts = @(9400, 9401, 9402, 9403, 9404, 9405, 9406, 9407, 9408)
$portsListening = 0

foreach ($port in $commonPorts) {
    $portCheck = netstat -ano | findstr ":$port "
    if ($portCheck) {
        $portsListening++
        Write-Host "   ✅ Port $port LISTENING" -ForegroundColor Green
    }
}

if ($portsListening -gt 0) {
    Write-Host "`n✅ SUCCESS: $portsListening server ports are listening" -ForegroundColor Green
} else {
    Write-Host "`n⚠️  WARNING: No server ports listening yet" -ForegroundColor Yellow
}

# Final summary
Write-Host "`n=====================================================================" -ForegroundColor Cyan
Write-Host "📋 VALIDATION SUMMARY" -ForegroundColor Cyan
Write-Host "=====================================================================" -ForegroundColor Cyan

if ($stillRunning) {
    Write-Host "✅ CRITICAL FIX VERIFIED: Launcher stays running (doesn't exit)" -ForegroundColor Green
} else {
    Write-Host "❌ CRITICAL ISSUE: Launcher exited prematurely" -ForegroundColor Red
}

Write-Host "`n💡 TO VIEW DASHBOARD:" -ForegroundColor Yellow
Write-Host "   Open browser: http://localhost:9000" -ForegroundColor White

Write-Host "`n💡 TO VIEW LOGS:" -ForegroundColor Yellow
Write-Host "   cd $launcherPath\logs" -ForegroundColor White
Write-Host "   Get-Content ultimate_launcher_*.log -Tail 50" -ForegroundColor White

Write-Host "`n💡 TO STOP LAUNCHER:" -ForegroundColor Yellow
Write-Host "   Stop-Process -Id $($process.Id)" -ForegroundColor White

Write-Host "`n====================================================================`n" -ForegroundColor Cyan
