# Installation script for Blender MCP Jewelry Design Tools
# For Windows PowerShell

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Blender MCP Jewelry Design - Installation" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Check for Python 3.10+
Write-Host "Checking Python version..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    $versionMatch = $pythonVersion -match "Python (\d+)\.(\d+)"
    if ($versionMatch) {
        $major = [int]$Matches[1]
        $minor = [int]$Matches[2]

        if ($major -lt 3 -or ($major -eq 3 -and $minor -lt 10)) {
            Write-Host "Error: Python 3.10+ is required. Found: $pythonVersion" -ForegroundColor Red
            exit 1
        }
        Write-Host "Python $pythonVersion detected" -ForegroundColor Green
    }
} catch {
    Write-Host "Error: Python is not installed or not in PATH" -ForegroundColor Red
    exit 1
}

# Install uv package manager
Write-Host ""
Write-Host "Installing uv package manager..." -ForegroundColor Yellow
try {
    $uvCheck = uv --version 2>&1
    Write-Host "uv already installed" -ForegroundColor Green
} catch {
    pip install uv
    Write-Host "uv installed successfully" -ForegroundColor Green
}

# Install blender-mcp
Write-Host ""
Write-Host "Installing blender-mcp..." -ForegroundColor Yellow
uv pip install blender-mcp
Write-Host "blender-mcp installed successfully" -ForegroundColor Green

# Get paths
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$RepoDir = Split-Path -Parent $ScriptDir
$AddonPath = Join-Path $RepoDir "blender_addon\jewelry_mcp_addon.py"

# Check if Blender is installed
Write-Host ""
Write-Host "Checking for Blender..." -ForegroundColor Yellow
$BlenderPath = $null

# Check common installation paths
$BlenderPaths = @(
    "C:\Program Files\Blender Foundation\Blender 4.3\blender.exe",
    "C:\Program Files\Blender Foundation\Blender 4.2\blender.exe",
    "C:\Program Files\Blender Foundation\Blender 4.1\blender.exe",
    "C:\Program Files\Blender Foundation\Blender 4.0\blender.exe",
    "C:\Program Files\Blender Foundation\Blender 3.6\blender.exe"
)

foreach ($path in $BlenderPaths) {
    if (Test-Path $path) {
        $BlenderPath = $path
        break
    }
}

if ($BlenderPath) {
    Write-Host "Blender found at: $BlenderPath" -ForegroundColor Green
} else {
    Write-Host "Warning: Blender not found in common locations" -ForegroundColor Yellow
    Write-Host "Please ensure Blender 3.6+ is installed"
}

# Setup Blender addon directory
Write-Host ""
Write-Host "Setting up Blender addon..." -ForegroundColor Yellow

$BlenderAddons = $null
$BlenderVersions = @("4.3", "4.2", "4.1", "4.0", "3.6")

foreach ($version in $BlenderVersions) {
    $testPath = "$env:APPDATA\Blender Foundation\Blender\$version\scripts\addons"
    $parentPath = Split-Path -Parent $testPath

    if (Test-Path (Split-Path -Parent $parentPath)) {
        $BlenderAddons = $testPath
        break
    }
}

if (-not $BlenderAddons) {
    $BlenderAddons = "$env:APPDATA\Blender Foundation\Blender\4.0\scripts\addons"
}

# Create directory if needed
if (-not (Test-Path $BlenderAddons)) {
    New-Item -ItemType Directory -Path $BlenderAddons -Force | Out-Null
}

# Copy addon
Copy-Item $AddonPath -Destination $BlenderAddons -Force
Write-Host "Addon copied to: $BlenderAddons" -ForegroundColor Green

# Configure Claude Code MCP
Write-Host ""
Write-Host "Configuring Claude Code MCP..." -ForegroundColor Yellow

try {
    $claudeCheck = claude --version 2>&1
    # Use cmd wrapper for Windows
    claude mcp add blender-jewelry -- cmd /c uvx blender-mcp
    Write-Host "Claude Code MCP configured" -ForegroundColor Green
} catch {
    Write-Host "Claude Code CLI not found" -ForegroundColor Yellow
    Write-Host "You'll need to manually configure MCP. See README for instructions."
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:"
Write-Host "1. Open Blender"
Write-Host "2. Go to Edit > Preferences > Add-ons"
Write-Host "3. Search for 'Jewelry MCP Server' and enable it"
Write-Host "4. In 3D View, press N to open sidebar"
Write-Host "5. Find 'Jewelry MCP' tab and click 'Start Server'"
Write-Host "6. Open Claude Code and use /mcp to verify connection"
Write-Host ""
Write-Host "Addon location: $BlenderAddons\jewelry_mcp_addon.py"
Write-Host ""
