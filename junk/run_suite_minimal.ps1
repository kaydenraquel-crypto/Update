<#
  Minimal launcher to start NovaSignal services without fancy UI output.
  - Starts SuperNova Bridge (:5000), Nova Trader (:8001), ML Predictor (:8003)
  - Verifies health endpoints
  - Leaves processes running
#>

$ErrorActionPreference = 'Stop'

function Start-ServiceProc {
  param(
    [string]$Name,
    [string]$FilePath,
    [string[]]$ArgList,
    [string]$WorkingDirectory
  )
  Write-Host "Starting $Name..." -ForegroundColor Cyan
  $p = Start-Process -FilePath $FilePath -ArgumentList $ArgList -WorkingDirectory $WorkingDirectory -PassThru -WindowStyle Hidden
  Start-Sleep -Seconds 2
  return $p
}

function Wait-Healthy {
  param(
    [string]$Url,
    [string]$Name,
    [int]$Attempts = 30
  )
  Write-Host "Waiting for $Name at $Url" -ForegroundColor Yellow
  for ($i=1; $i -le $Attempts; $i++) {
    try {
      $r = Invoke-WebRequest -Uri $Url -TimeoutSec 2 -UseBasicParsing
      if ($r.StatusCode -eq 200) { Write-Host "$Name is healthy" -ForegroundColor Green; return $true }
    } catch {}
    Start-Sleep -Seconds 2
  }
  Write-Host "$Name did not respond healthy in time" -ForegroundColor Red
  return $false
}

Write-Host "Killing existing python/dotnet instances..." -ForegroundColor Yellow
Get-Process -Name python, dotnet -ErrorAction SilentlyContinue | Stop-Process -Force
Start-Sleep -Seconds 2

# Prefer repo .venv python if available
$repoRoot = $PSScriptRoot
# Prefer system Python where dependencies were installed
$venvPy = Join-Path $repoRoot ".venv/Scripts/python.exe"
$python = "python"

# Start services
$pBridge    = Start-ServiceProc -Name "SuperNova Bridge" -FilePath $python -ArgList @("backend/supernova_bridge.py") -WorkingDirectory $repoRoot
$pTrader    = Start-ServiceProc -Name "Nova Trader"      -FilePath $python -ArgList @("-m","nova_trader.main","--host","localhost","--port","8001") -WorkingDirectory $repoRoot
$pPredictor = Start-ServiceProc -Name "ML Predictor"     -FilePath $python -ArgList @("backend/ml-predictor/predictor_service.py") -WorkingDirectory $repoRoot

# Verify health endpoints
$ok1 = Wait-Healthy -Url "http://localhost:5000/health" -Name "SuperNova Bridge"
$ok2 = Wait-Healthy -Url "http://localhost:8001/api/health" -Name "Nova Trader"
$ok3 = Wait-Healthy -Url "http://localhost:8003/health" -Name "ML Predictor"

if ($ok1 -and $ok2 -and $ok3) {
  Write-Host "All services are up." -ForegroundColor Green
} else {
  Write-Host "One or more services failed health checks." -ForegroundColor Red
}

Write-Host "Done. Use stop_nova_suite.ps1 or kill processes to stop." -ForegroundColor Gray
