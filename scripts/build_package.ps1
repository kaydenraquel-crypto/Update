Param(
    [string]$Version = "1.0.0",
    [string]$DriveFolder = "",
    [switch]$IncludePython,
    [string]$PythonVersion = "3.11.9",
    [string]$GoogleDriveUpdateFileId = "",
    [string]$GoogleDriveVersionFileId = ""
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Write-Info($msg) { Write-Host "[INFO] $msg" -ForegroundColor Cyan }
function Write-Ok($msg) { Write-Host "[OK]   $msg" -ForegroundColor Green }
function Write-Warn($msg) { Write-Host "[WARN] $msg" -ForegroundColor Yellow }
function Write-Err($msg) { Write-Host "[ERR]  $msg" -ForegroundColor Red }

# Enable Zip extraction via .NET for .whl files
Add-Type -AssemblyName System.IO.Compression.FileSystem

$Root = (Resolve-Path "$PSScriptRoot\..\").Path
Set-Location $Root

$BuildDir = Join-Path $Root 'build'
$OutLauncher = Join-Path $BuildDir 'launcher'
$OutDesktop = Join-Path $BuildDir 'desktop'
$PackageDir = Join-Path $Root 'package'
$ReleaseDir = Join-Path $Root 'release'

Write-Info "Preparing output directories"
New-Item -ItemType Directory -Force -Path $BuildDir | Out-Null
if (Test-Path $PackageDir) { Remove-Item -Recurse -Force $PackageDir }
New-Item -ItemType Directory -Force -Path $PackageDir | Out-Null
New-Item -ItemType Directory -Force -Path $ReleaseDir | Out-Null

# 1) Build Launcher (self-contained)
Write-Info "Building Launcher (Release, self-contained)"
dotnet publish .\launcher\NovaSignalLauncher.csproj -c Release -r win-x64 -p:PublishSingleFile=true -p:SelfContained=true -o $OutLauncher | Out-Null
Copy-Item -Path (Join-Path $OutLauncher 'NovaSignalLauncher.exe') -Destination (Join-Path $PackageDir 'NovaSignalLauncher.exe') -Force

# 2) Build Desktop App
Write-Info "Building Desktop UI (Release)"
dotnet publish .\frontend\desktop-ui\NovaSignalDesktop.csproj -c Release -r win-x64 -o $OutDesktop | Out-Null
$DesktopTarget = Join-Path $PackageDir 'frontend\desktop-ui'
New-Item -ItemType Directory -Force -Path $DesktopTarget | Out-Null
if (Test-Path $OutDesktop) {
  Copy-Item -Path (Join-Path $OutDesktop '*') -Destination $DesktopTarget -Recurse -Force
} else {
  Write-Warn "Publish output missing; falling back to bin/Release build if available."
  $BinRelease = Join-Path $Root 'frontend\desktop-ui\bin\Release\net8.0-windows'
  if (Test-Path (Join-Path $BinRelease 'NovaSignalDesktop.exe')) {
    Copy-Item -Path (Join-Path $BinRelease '*') -Destination $DesktopTarget -Recurse -Force
  } else {
    Write-Warn "No desktop build found. Launcher will attempt 'dotnet run' as fallback."
  }
}

# 3) Build Web (SuperNova-Web preferred; fallback to webapp)
Write-Info "Building Web frontend"
$npm = Get-Command npm -ErrorAction SilentlyContinue
$SupernovaFrontend = Join-Path $Root 'supernova-web\frontend'
$WebappDir = Join-Path $Root 'webapp'

$chosenWeb = $null
if (Test-Path (Join-Path $SupernovaFrontend 'package.json')) { $chosenWeb = $SupernovaFrontend }
elseif (Test-Path (Join-Path $WebappDir 'package.json')) { $chosenWeb = $WebappDir }

if ($chosenWeb -and $npm) {
  Push-Location $chosenWeb
  try {
    if (Test-Path .\node_modules) {
      Write-Info "node_modules exists; npm run build"
    } else {
      if (Test-Path .\package-lock.json) {
        cmd /c "npm ci" | Out-Null
      } else {
        Write-Warn "package-lock.json missing; using 'npm install'"
        cmd /c "npm install" | Out-Null
      }
    }
    cmd /c "npm run build" | Out-Null
  } finally {
    Pop-Location
  }
} elseif (-not $npm) {
  Write-Warn "npm not found; skipping web build. Using existing dist if present."
}

$WebDistSrcPrimary = Join-Path $SupernovaFrontend 'dist'
$WebDistSrcFallback = Join-Path $WebappDir 'dist'
$WebDistDstPrimary = Join-Path $PackageDir 'supernova-web\frontend\dist'
$WebDistDstCompat = Join-Path $PackageDir 'webapp\dist'

if (Test-Path $WebDistSrcPrimary) {
  New-Item -ItemType Directory -Force -Path $WebDistDstPrimary | Out-Null
  Copy-Item -Path (Join-Path $WebDistSrcPrimary '*') -Destination $WebDistDstPrimary -Recurse -Force
  # Also mirror to legacy location so launcher compatibility remains
  New-Item -ItemType Directory -Force -Path $WebDistDstCompat | Out-Null
  Copy-Item -Path (Join-Path $WebDistSrcPrimary '*') -Destination $WebDistDstCompat -Recurse -Force
  Write-Ok "Copied supernova-web/frontend/dist"
} elseif (Test-Path $WebDistSrcFallback) {
  New-Item -ItemType Directory -Force -Path $WebDistDstCompat | Out-Null
  Copy-Item -Path (Join-Path $WebDistSrcFallback '*') -Destination $WebDistDstCompat -Recurse -Force
  Write-Ok "Copied webapp/dist"
} else {
  Write-Warn "No dist found. Web mode will fall back to npm dev."
}

# 4) Copy backend sources needed at runtime
Write-Info "Copying backend and nova_trader sources"
Copy-Item -Path .\backend -Destination (Join-Path $PackageDir 'backend') -Recurse -Force
Copy-Item -Path .\nova_trader -Destination (Join-Path $PackageDir 'nova_trader') -Recurse -Force
foreach ($envFile in @('.env', '.env.example', '.env.local')) {
  if (Test-Path (Join-Path $Root $envFile)) {
    Copy-Item (Join-Path $Root $envFile) -Destination (Join-Path $PackageDir $envFile) -Force
  }
}

# 5) Optional: Bundle portable Python runtime and site-packages
if ($IncludePython) {
    Write-Info "Bundling portable Python $PythonVersion"
    $PyUrl = "https://www.python.org/ftp/python/$PythonVersion/python-$PythonVersion-embed-amd64.zip"
    $PyZip = Join-Path $BuildDir "python-$PythonVersion-embed-amd64.zip"
    Invoke-WebRequest -Uri $PyUrl -OutFile $PyZip

  $PyDst = Join-Path $PackageDir 'runtime\python'
  New-Item -ItemType Directory -Force -Path $PyDst | Out-Null
  Expand-Archive -Path $PyZip -DestinationPath $PyDst -Force

  # Ensure site-packages directory exists and Python search path includes it
  $SitePackages = Join-Path $PyDst 'Lib\site-packages'
  New-Item -ItemType Directory -Force -Path $SitePackages | Out-Null

  $pthFile = Get-ChildItem $PyDst -Filter "python*.pth" -File | Select-Object -First 1
  if (-not $pthFile) { $pthFile = Get-ChildItem $PyDst -Filter "python*. _pth" -File | Select-Object -First 1 }
  if (-not $pthFile) { $pthFile = Get-ChildItem $PyDst -Filter "python*._pth" -File | Select-Object -First 1 }
  if ($pthFile) {
    $pthPath = $pthFile.FullName
    $content = Get-Content $pthPath
    # Add local paths and enable site
    if ($content -notmatch 'Lib\\site-packages') { $content += "`nLib\\site-packages" }
    if ($content -notmatch '^\.$') { $content += "`n." }
    if ($content -notmatch 'import site') { $content += "`nimport site" }
    Set-Content -Path $pthPath -Value $content -NoNewline
  } else {
    Write-Warn "Could not locate python*._pth to adjust import paths."
  }

  # Prepare wheels for target Python version (cp tag)
  $DevPy = Join-Path $Root '.venv\Scripts\python.exe'
  if (-not (Test-Path $DevPy)) { $DevPy = 'python' }

  $Req = Join-Path $Root 'nova_trader\requirements.txt'
  $pyMajMin = ($PythonVersion -split '\.')[0..1] -join '.'
  $abiTag = 'cp' + ($pyMajMin -replace '\.', '')
  $WheelDir = Join-Path $BuildDir "wheels_$abiTag"
  New-Item -ItemType Directory -Force -Path $WheelDir | Out-Null

  Write-Info "Downloading wheels for $abiTag (win_amd64)"
  & $DevPy -m pip download -r $Req --platform win_amd64 --python-version $pyMajMin --implementation cp --abi $abiTag --only-binary=:all: --dest $WheelDir
  & $DevPy -m pip download python-dotenv pydantic --platform win_amd64 --python-version $pyMajMin --implementation cp --abi $abiTag --only-binary=:all: --dest $WheelDir

  Write-Info "Extracting wheels into site-packages"
  Get-ChildItem $WheelDir -Filter *.whl | ForEach-Object {
    $zipPath = $_.FullName
    $archive = [System.IO.Compression.ZipFile]::OpenRead($zipPath)
    try {
      foreach ($entry in $archive.Entries) {
        $target = Join-Path $SitePackages $entry.FullName
        $targetDir = Split-Path -Path $target -Parent
        if (-not (Test-Path $targetDir)) { New-Item -ItemType Directory -Force -Path $targetDir | Out-Null }
        if ($entry.FullName.EndsWith('/')) { continue }
        [System.IO.Compression.ZipFileExtensions]::ExtractToFile($entry, $target, $true)
      }
    } finally {
      $archive.Dispose()
    }
  }
  Write-Ok "Bundled Python runtime and site-packages (wheel extraction)"
} else {
    Write-Warn "Skipping bundled Python. Backend requires system Python and pip packages."
}

# 6) Create/Update version.json in package
Write-Info "Preparing version.json"
$VersionJsonPath = Join-Path $Root 'version.json'
$VersionObj = @{}
if (Test-Path $VersionJsonPath) {
  $VersionObj = Get-Content $VersionJsonPath | ConvertFrom-Json
} else {
  $VersionObj = [pscustomobject]@{ version = $Version; build = (Get-Date -Format 'yyyyMMdd.fff'); }
}
$VersionObj.version = $Version
$VersionObj.build = (Get-Date -Format 'yyyyMMdd.HHmmss')

if ($DriveFolder -and (Test-Path $DriveFolder)) {
  $vPath = (Join-Path $DriveFolder 'version.json')
  $uPath = (Join-Path $DriveFolder 'update.zip')
  $VersionObj.versionCheckUrl = "file:///$($vPath -replace '\\','/')"
  $VersionObj.updateUrl = "file:///$($uPath -replace '\\','/')"
} elseif ($GoogleDriveUpdateFileId) {
  $VersionObj.updateUrl = "https://drive.google.com/uc?export=download&id=$GoogleDriveUpdateFileId"
  if ($GoogleDriveVersionFileId) {
    $VersionObj.versionCheckUrl = "https://drive.google.com/uc?export=download&id=$GoogleDriveVersionFileId"
  }
}

$PkgVersionPath = Join-Path $PackageDir 'version.json'
$VersionObj | ConvertTo-Json -Depth 6 | Set-Content -Path $PkgVersionPath -Encoding UTF8

# 7) Create update.zip
Write-Info "Creating update.zip"
$UpdateZip = Join-Path $ReleaseDir 'update.zip'
if (Test-Path $UpdateZip) { Remove-Item $UpdateZip -Force }
Compress-Archive -Path (Join-Path $PackageDir '*') -DestinationPath $UpdateZip -Force
Copy-Item -Path $PkgVersionPath -Destination (Join-Path $ReleaseDir 'version.json') -Force
Write-Ok "Package ready: $UpdateZip"

if ($DriveFolder -and (Test-Path $DriveFolder)) {
  Write-Info "Copying artifacts to local Google Drive folder"
  Copy-Item $UpdateZip -Destination (Join-Path $DriveFolder 'update.zip') -Force
  Copy-Item (Join-Path $ReleaseDir 'version.json') -Destination (Join-Path $DriveFolder 'version.json') -Force
  Write-Ok "Copied update.zip and version.json to $DriveFolder"
}

Write-Ok "Done"
