# Meet AI - Build Executable Script
# This script builds the Meet AI application into a standalone executable

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Meet AI - Executable Builder" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "[1/5] Checking Python installation..." -ForegroundColor Yellow
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "X Python is not installed or not in PATH!" -ForegroundColor Red
    Write-Host "Please install Python 3.12 or higher from python.org" -ForegroundColor Red
    exit 1
}
Write-Host "V Found: $pythonVersion" -ForegroundColor Green
Write-Host ""

# Check if uv is installed
Write-Host "[2/5] Checking UV package manager..." -ForegroundColor Yellow
$uvCheck = uv --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "! UV not found. Installing UV..." -ForegroundColor Yellow
    pip install uv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "X Failed to install UV!" -ForegroundColor Red
        exit 1
    }
}
Write-Host "V UV is ready" -ForegroundColor Green
Write-Host ""

# Install dependencies including PyInstaller
Write-Host "[3/5] Installing dependencies (this may take a few minutes)..." -ForegroundColor Yellow
Write-Host "Installing PyInstaller..." -ForegroundColor Gray
uv pip install pyinstaller
if ($LASTEXITCODE -ne 0) {
    Write-Host "X Failed to install PyInstaller!" -ForegroundColor Red
    exit 1
}

Write-Host "Installing project dependencies..." -ForegroundColor Gray
uv pip install -e .
if ($LASTEXITCODE -ne 0) {
    Write-Host "X Failed to install dependencies!" -ForegroundColor Red
    exit 1
}
Write-Host "V Dependencies installed" -ForegroundColor Green
Write-Host ""

# Clean previous builds
Write-Host "[4/5] Cleaning previous builds..." -ForegroundColor Yellow
if (Test-Path "dist") {
    Remove-Item -Path "dist" -Recurse -Force
    Write-Host "V Cleaned dist folder" -ForegroundColor Green
}
if (Test-Path "build") {
    Remove-Item -Path "build" -Recurse -Force
    Write-Host "V Cleaned build folder" -ForegroundColor Green
}
Write-Host ""

# Build the executable
Write-Host "[5/5] Building executable (this will take several minutes)..." -ForegroundColor Yellow
Write-Host "Please wait..." -ForegroundColor Gray
Write-Host ""

uv run pyinstaller meet-ai.spec --clean --noconfirm

if ($LASTEXITCODE -eq 0)
{
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "  V BUILD SUCCESSFUL!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Your executable is ready at:" -ForegroundColor Cyan
    Write-Host "  dist\MeetAI\MeetAI.exe" -ForegroundColor White
    Write-Host ""
    Write-Host "To distribute your application:" -ForegroundColor Yellow
    Write-Host "  1. Copy the entire 'dist\MeetAI' folder" -ForegroundColor White
    Write-Host "  2. Make sure to include your .env file with API keys" -ForegroundColor White
    Write-Host "  3. Run MeetAI.exe from the folder" -ForegroundColor White
    Write-Host ""
    Write-Host "! Note: The first run may take longer as Windows Defender scans the exe" -ForegroundColor Yellow
    Write-Host ""
    
    $response = Read-Host "Would you like to open the dist folder? (Y/N)"
    if ($response -eq "Y" -or $response -eq "y")
    {
        explorer "dist\MeetAI"
    }
}
else
{
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "  X BUILD FAILED!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please check the error messages above." -ForegroundColor Yellow
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "  - Missing dependencies: Run 'uv pip install -e .' first" -ForegroundColor White
    Write-Host "  - Antivirus blocking: Temporarily disable antivirus" -ForegroundColor White
    Write-Host "  - Permission issues: Run as administrator" -ForegroundColor White
    Write-Host ""
    exit 1
}
