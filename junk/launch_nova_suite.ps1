# NovaSignal Desktop Suite Launcher (PowerShell)
# Enhanced version with better error handling and status checking

Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "    NovaSignal Desktop Suite Launcher" -ForegroundColor Green
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host ""

# Set window title
$host.ui.RawUI.WindowTitle = "NovaSignal Suite Launcher"

# Change to script directory
Set-Location $PSScriptRoot

# Create logs directory if it doesn't exist
if (-not (Test-Path "logs")) {
    New-Item -ItemType Directory -Name "logs" | Out-Null
}

# Get timestamp for log files
$timestamp = Get-Date -Format "yyyy-MM-dd_HH-mm-ss"

Write-Host "$(Get-Date -Format 'HH:mm:ss') Starting NovaSignal Desktop Suite..." -ForegroundColor Yellow
Write-Host ""

# Function to check if a port is in use
function Test-Port {
    param([int]$Port)
    try {
        $connection = New-Object System.Net.Sockets.TcpClient
        $connection.Connect("localhost", $Port)
        $connection.Close()
        return $true
    }
    catch {
        return $false
    }
}

# Function to wait for service to be ready
function Wait-ForService {
    param([string]$Url, [string]$ServiceName, [int]$MaxAttempts = 30)
    
    Write-Host "Waiting for $ServiceName to be ready..." -ForegroundColor Yellow
    
    for ($i = 1; $i -le $MaxAttempts; $i++) {
        try {
            $response = Invoke-WebRequest -Uri $Url -TimeoutSec 2 -ErrorAction Stop
            if ($response.StatusCode -eq 200) {
                Write-Host "  ✓ $ServiceName is ready!" -ForegroundColor Green
                return $true
            }
        }
        catch {
            # Service not ready yet
        }
        
        Write-Host "  Attempt $i/$MaxAttempts..." -ForegroundColor DarkYellow
        Start-Sleep -Seconds 2
    }
    
    Write-Host "  ✗ $ServiceName failed to start within timeout" -ForegroundColor Red
    return $false
}

# Kill existing processes to avoid conflicts
Write-Host "$(Get-Date -Format 'HH:mm:ss') Cleaning up existing processes..." -ForegroundColor Yellow
Get-Process -Name "python" -ErrorAction SilentlyContinue | Stop-Process -Force
Get-Process -Name "NovaSignalDesktop" -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 3

# Start SuperNova Bridge
Write-Host "$(Get-Date -Format 'HH:mm:ss') Starting SuperNova Bridge (Port 5000)..." -ForegroundColor Cyan
$env:SUPERNOVA_PORT = "5000"
$env:PYTHONIOENCODING = "utf-8"
$bridgeProcess = Start-Process -FilePath "python" -ArgumentList "supernova_bridge.py" -WorkingDirectory "backend" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 3

# Start Nova Trader
Write-Host "$(Get-Date -Format 'HH:mm:ss') Starting Nova Trader (Port 8001)..." -ForegroundColor Cyan
$traderProcess = Start-Process -FilePath "python" -ArgumentList "-m", "nova_trader.main", "--host", "localhost", "--port", "8001" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 5

# Start ML Predictor Service  
Write-Host "$(Get-Date -Format 'HH:mm:ss') Starting ML Predictor Service (Port 8003)..." -ForegroundColor Cyan
$predictorProcess = Start-Process -FilePath "python" -ArgumentList "predictor_service.py" -WorkingDirectory "backend/ml-predictor" -PassThru -WindowStyle Hidden
Start-Sleep -Seconds 5

Write-Host ""
Write-Host "===============================================" -ForegroundColor Cyan
Write-Host "Verifying Services..." -ForegroundColor Yellow
Write-Host "===============================================" -ForegroundColor Cyan

# Wait for and verify each service
$bridgeReady = Wait-ForService -Url "http://localhost:5000/health" -ServiceName "SuperNova Bridge"
$traderReady = Wait-ForService -Url "http://localhost:8001/api/health" -ServiceName "Nova Trader"  
$predictorReady = Wait-ForService -Url "http://localhost:8003/health" -ServiceName "ML Predictor"

# Start Desktop UI only if backend services are ready
if ($bridgeReady -and $traderReady -and $predictorReady) {
    Write-Host ""
    Write-Host "$(Get-Date -Format 'HH:mm:ss') All backend services ready! Starting Desktop UI..." -ForegroundColor Green
    $uiProcess = Start-Process -FilePath "dotnet" -ArgumentList "run", "--configuration", "Release" -WorkingDirectory "frontend/desktop-ui" -PassThru
    
    Write-Host ""
    Write-Host "===============================================" -ForegroundColor Green
    Write-Host "NovaSignal Suite Launch Successful!" -ForegroundColor Green
    Write-Host "===============================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Services Running:" -ForegroundColor White
    Write-Host "  ✓ SuperNova Bridge: http://localhost:5000" -ForegroundColor Green
    Write-Host "  ✓ Nova Trader:      http://localhost:8001" -ForegroundColor Green
    Write-Host "  ✓ ML Predictor:     http://localhost:8003" -ForegroundColor Green
    Write-Host "  ✓ Desktop UI:       Starting..." -ForegroundColor Green
    Write-Host ""
    Write-Host "Log files location: logs/" -ForegroundColor Gray
    Write-Host ""
    Write-Host "The Desktop UI should open automatically." -ForegroundColor White
    Write-Host "All services are running in the background." -ForegroundColor White
    Write-Host ""
    Write-Host "To stop all services, run: ./stop_nova_suite.ps1" -ForegroundColor Yellow
} else {
    Write-Host ""
    Write-Host "===============================================" -ForegroundColor Red
    Write-Host "Launch Failed!" -ForegroundColor Red
    Write-Host "===============================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Some services failed to start. Check the logs for details." -ForegroundColor Red
    Write-Host "Try running the individual services manually to diagnose issues." -ForegroundColor Yellow
}

Write-Host ""
Read-Host "Press Enter to continue"