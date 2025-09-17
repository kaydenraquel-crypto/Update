Param(
  [string]$Version = "1.0.0",
  [string]$DriveFolder = "G:\\My Drive\\NovaSuite",
  [switch]$IncludePython,
  [string]$PythonVersion = "3.11.9"
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Write-Info($msg) { Write-Host "[INFO] $msg" -ForegroundColor Cyan }
function Write-Ok($msg) { Write-Host "[OK]   $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "[WARN] $msg" -ForegroundColor Yellow }
function Write-Err($msg) { Write-Host "[ERR]  $msg" -ForegroundColor Red }

$Root = (Resolve-Path "$PSScriptRoot\..\").Path
Set-Location $Root

# 1) Build package and push to local Google Drive folder
Write-Info "Building package and syncing to Drive folder: $DriveFolder"
$pkgScript = Join-Path $PSScriptRoot 'build_package.ps1'
$pkgArgs = @('-Version', $Version, '-DriveFolder', $DriveFolder, '-PythonVersion', $PythonVersion)
if ($IncludePython) { $pkgArgs += '-IncludePython' }
& powershell -NoProfile -ExecutionPolicy Bypass -File $pkgScript @pkgArgs | Write-Output

$PackageDir = Join-Path $Root 'package'
$ReleaseDir = Join-Path $Root 'release'
$InstallerIss = Join-Path $Root 'installer\NovaSignalInstaller.iss'

# 2) Compile Inno Setup installer if ISCC is available
$isccPaths = @(
  (Join-Path ${env:ProgramFiles(x86)} 'Inno Setup 6\ISCC.exe'),
  (Join-Path ${env:ProgramFiles} 'Inno Setup 6\ISCC.exe'),
  'C:\Program Files (x86)\Inno Setup 6\ISCC.exe',
  'C:\Program Files\Inno Setup 6\ISCC.exe',
  (Join-Path $env:LOCALAPPDATA 'Programs\Inno Setup 6\ISCC.exe')
)

$ISCC = $isccPaths | Where-Object { Test-Path $_ } | Select-Object -First 1
if (-not $ISCC) {
  Write-Warn "Inno Setup Compiler (ISCC.exe) not found. Skipping installer build."
  Write-Host "Install Inno Setup 6 from https://jrsoftware.org/isinfo.php then rerun:" -ForegroundColor Yellow
  Write-Host "  pwsh scripts/build_installer.ps1 -Version $Version -IncludePython" -ForegroundColor Yellow
  exit 0
}

Write-Info "Compiling Inno Setup installer with ISCC: $ISCC"

# Ensure output directory exists
New-Item -ItemType Directory -Force -Path $ReleaseDir | Out-Null

# Convert paths to absolute
$absPackage = (Resolve-Path $PackageDir).Path
$absRelease = (Resolve-Path $ReleaseDir).Path

# Build command
& "$ISCC" /DAppVersion="$Version" /DSourceDir="$absPackage" /DOutputDir="$absRelease" "$InstallerIss" | Write-Output

Write-Ok "Installer build complete. See $ReleaseDir for the .exe"
