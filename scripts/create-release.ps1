# NovaSignal Desktop Release Creator
# This script creates a GitHub release with the application files

param(
    [Parameter(Mandatory=$true)]
    [string]$Version,

    [Parameter(Mandatory=$false)]
    [string]$ReleaseNotes = "Bug fixes and improvements"
)

$ErrorActionPreference = "Stop"

Write-Host "🚀 Creating NovaSignal Desktop Release v$Version" -ForegroundColor Green

# Validate version format
if ($Version -notmatch "^\d+\.\d+\.\d+$") {
    Write-Error "Version must be in format x.y.z (e.g., 1.0.1)"
    exit 1
}

# Update version.json
$versionFile = "version.json"
if (Test-Path $versionFile) {
    $versionData = Get-Content $versionFile | ConvertFrom-Json
    $versionData.version = $Version
    $versionData.releaseDate = (Get-Date).ToString("yyyy-MM-dd")
    $versionData.build = (Get-Date).ToString("yyyyMMdd.HHmm")
    $versionData.releaseNotes = $ReleaseNotes

    $versionData | ConvertTo-Json -Depth 10 | Set-Content $versionFile
    Write-Host "✅ Updated version.json to v$Version" -ForegroundColor Green
}

# Build desktop application
Write-Host "🔨 Building desktop application..." -ForegroundColor Yellow
Set-Location "frontend/desktop-ui"
dotnet clean -c Release
dotnet build -c Release
if ($LASTEXITCODE -ne 0) {
    Write-Error "Desktop build failed"
    exit 1
}
Set-Location "../.."

# Build launcher
Write-Host "🔨 Building launcher..." -ForegroundColor Yellow
Set-Location "launcher"
dotnet clean -c Release
dotnet build -c Release
if ($LASTEXITCODE -ne 0) {
    Write-Error "Launcher build failed"
    exit 1
}
Set-Location ".."

# Create release package
$releaseDir = "release/v$Version"
$packageName = "NovaSignal-Desktop-v$Version.zip"

Write-Host "📦 Creating release package..." -ForegroundColor Yellow

# Clean and create release directory
if (Test-Path $releaseDir) {
    Remove-Item $releaseDir -Recurse -Force
}
New-Item -ItemType Directory -Path $releaseDir -Force | Out-Null

# Copy application files
$desktopSource = "frontend/desktop-ui/bin/Release/net8.0-windows"
$launcherSource = "launcher/bin/Release/net8.0-windows/win-x64"

if (Test-Path $desktopSource) {
    Copy-Item $desktopSource -Destination "$releaseDir/desktop-ui" -Recurse
    Write-Host "✅ Copied desktop application" -ForegroundColor Green
}

if (Test-Path $launcherSource) {
    Copy-Item $launcherSource -Destination "$releaseDir/launcher" -Recurse
    Write-Host "✅ Copied launcher" -ForegroundColor Green
}

# Copy webapp dist if it exists
$webappDist = "webapp/dist"
if (Test-Path $webappDist) {
    Copy-Item $webappDist -Destination "$releaseDir/webapp" -Recurse
    Write-Host "✅ Copied webapp" -ForegroundColor Green
}

# Copy essential files
Copy-Item "version.json" -Destination $releaseDir
Copy-Item "README.md" -Destination $releaseDir
Copy-Item "UPDATE_SETUP_GUIDE.md" -Destination $releaseDir -ErrorAction SilentlyContinue

# Create ZIP package
Write-Host "🗜️ Creating ZIP package..." -ForegroundColor Yellow
$zipPath = "release/$packageName"
if (Test-Path $zipPath) {
    Remove-Item $zipPath -Force
}

# Use .NET compression (works on all Windows versions)
Add-Type -AssemblyName System.IO.Compression.FileSystem
[System.IO.Compression.ZipFile]::CreateFromDirectory($releaseDir, $zipPath)

Write-Host "✅ Created $zipPath" -ForegroundColor Green

# Display package info
$zipSize = [math]::Round((Get-Item $zipPath).Length / 1MB, 2)
Write-Host "📊 Package size: $zipSize MB" -ForegroundColor Cyan

# Create release notes file
$releaseNotesFile = "release/RELEASE_NOTES_v$Version.md"
@"
# NovaSignal Desktop v$Version

## Release Information
- **Version**: $Version
- **Release Date**: $(Get-Date -Format "yyyy-MM-dd")
- **Package Size**: $zipSize MB

## What's New
$ReleaseNotes

## Installation Instructions
1. Download ``$packageName``
2. Extract to your desired location
3. Run ``launcher/NovaSignalLauncher.exe``
4. Choose Desktop or Web version

## System Requirements
- Windows 10/11 (64-bit)
- .NET 8.0 Runtime
- 4GB RAM minimum
- 1GB disk space

## Updates
This version includes automatic update detection. The launcher will notify you when newer versions are available.

---
**Download**: [NovaSignal-Desktop-v$Version.zip](../../releases/download/v$Version/$packageName)
"@ | Set-Content $releaseNotesFile

Write-Host "📝 Created release notes: $releaseNotesFile" -ForegroundColor Green

Write-Host "`n🎉 Release v$Version is ready!" -ForegroundColor Green
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Commit and push changes: git add . && git commit -m 'Release v$Version' && git push" -ForegroundColor White
Write-Host "2. Create GitHub release: gh release create v$Version $zipPath --title 'NovaSignal Desktop v$Version' --notes-file $releaseNotesFile" -ForegroundColor White
Write-Host "3. Or manually upload $zipPath to GitHub Releases" -ForegroundColor White

Write-Host "`n📦 Package location: $zipPath" -ForegroundColor Cyan