# NovaSignal Desktop Suite Stopper (PowerShell)

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "    NovaSignal Desktop Suite Stopper" -ForegroundColor Red
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# Set window title
$host.ui.RawUI.WindowTitle = "NovaSignal Suite Stopper"

Write-Host "$(Get-Date -Format 'HH:mm:ss') Stopping NovaSignal Desktop Suite..." -ForegroundColor Yellow
Write-Host ""

# Function to check if a service is running
function Test-ServiceRunning {
    param([string]$Url, [string]$ServiceName)
    try {
        $response = Invoke-WebRequest -Uri $Url -TimeoutSec 2 -ErrorAction Stop
        return $response.StatusCode -eq 200
    }
    catch {
        return $false
    }
}

# Stop Desktop UI
Write-Host "$(Get-Date -Format 'HH:mm:ss') Stopping Desktop UI..." -ForegroundColor Yellow
$uiProcesses = Get-Process -Name "NovaSignalDesktop" -ErrorAction SilentlyContinue
if ($uiProcesses) {
    $uiProcesses | Stop-Process -Force
    Write-Host "  ✓ Desktop UI stopped" -ForegroundColor Green
} else {
    Write-Host "  - Desktop UI was not running" -ForegroundColor Gray
}

# Stop .NET processes
Write-Host "$(Get-Date -Format 'HH:mm:ss') Stopping .NET processes..." -ForegroundColor Yellow
$dotnetProcesses = Get-Process -Name "dotnet" -ErrorAction SilentlyContinue
if ($dotnetProcesses) {
    $dotnetProcesses | Stop-Process -Force
    Write-Host "  ✓ .NET processes stopped" -ForegroundColor Green
} else {
    Write-Host "  - No .NET processes were running" -ForegroundColor Gray
}

# Stop Python services
Write-Host "$(Get-Date -Format 'HH:mm:ss') Stopping Python services..." -ForegroundColor Yellow
$pythonProcesses = Get-Process -Name "python" -ErrorAction SilentlyContinue
if ($pythonProcesses) {
    $pythonProcesses | Stop-Process -Force
    Write-Host "  ✓ Python services stopped" -ForegroundColor Green
} else {
    Write-Host "  - No Python services were running" -ForegroundColor Gray
}

# Wait for cleanup
Start-Sleep -Seconds 3

Write-Host ""
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "Service Status Verification:" -ForegroundColor Yellow
Write-Host "===============================================" -ForegroundColor Cyan

# Check if services are actually stopped
$bridgeRunning = Test-ServiceRunning -Url "http://localhost:5000/health" -ServiceName "SuperNova Bridge"
$traderRunning = Test-ServiceRunning -Url "http://localhost:8001/api/health" -ServiceName "Nova Trader"
$predictorRunning = Test-ServiceRunning -Url "http://localhost:8003/health" -ServiceName "ML Predictor"
$uiRunning = Get-Process -Name "NovaSignalDesktop" -ErrorAction SilentlyContinue

if (-not $bridgeRunning) {
    Write-Host "  ✓ SuperNova Bridge: STOPPED" -ForegroundColor Green
} else {
    Write-Host "  ⚠ SuperNova Bridge: STILL RUNNING" -ForegroundColor Red
}

if (-not $traderRunning) {
    Write-Host "  ✓ Nova Trader: STOPPED" -ForegroundColor Green  
} else {
    Write-Host "  ⚠ Nova Trader: STILL RUNNING" -ForegroundColor Red
}

if (-not $predictorRunning) {
    Write-Host "  ✓ ML Predictor: STOPPED" -ForegroundColor Green
} else {
    Write-Host "  ⚠ ML Predictor: STILL RUNNING" -ForegroundColor Red
}

if (-not $uiRunning) {
    Write-Host "  ✓ Desktop UI: STOPPED" -ForegroundColor Green
} else {
    Write-Host "  ⚠ Desktop UI: STILL RUNNING" -ForegroundColor Red
}

Write-Host ""
if (-not $bridgeRunning -and -not $traderRunning -and -not $predictorRunning -and -not $uiRunning) {
    Write-Host "===============================================" -ForegroundColor Green
    Write-Host "NovaSignal Suite Stopped Successfully!" -ForegroundColor Green
    Write-Host "===============================================" -ForegroundColor Green
} else {
    Write-Host "===============================================" -ForegroundColor Yellow
    Write-Host "Some services may still be running" -ForegroundColor Yellow
    Write-Host "===============================================" -ForegroundColor Yellow
    Write-Host "You may need to manually close any remaining windows." -ForegroundColor Yellow
}

Write-Host ""
Read-Host "Press Enter to continue"