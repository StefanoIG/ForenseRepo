# Flask Vulnerable Lab - Startup Script for Windows
# Run with: .\start.ps1

Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Flask Vulnerable Lab - Windows Startup" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""

# Check if Python is installed
Write-Host "[*] Checking Python installation..." -ForegroundColor Yellow
$python = Get-Command python -ErrorAction SilentlyContinue
if (-not $python) {
    Write-Host "[-] Python not found. Please install Python 3.7+" -ForegroundColor Red
    exit 1
}

$pythonVersion = python --version 2>&1
Write-Host "[+] Found: $pythonVersion" -ForegroundColor Green

# Check if venv exists
$venvPath = Join-Path $PSScriptRoot "venv"
if (-not (Test-Path $venvPath)) {
    Write-Host "[*] Creating virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "[+] Virtual environment created" -ForegroundColor Green
}

# Activate venv
Write-Host "[*] Activating virtual environment..." -ForegroundColor Yellow
& "$venvPath\Scripts\Activate.ps1"

# Install requirements
Write-Host "[*] Installing dependencies..." -ForegroundColor Yellow
pip install -q -r requirements.txt
Write-Host "[+] Dependencies installed" -ForegroundColor Green

# Initialize database
Write-Host "[*] Initializing database..." -ForegroundColor Yellow
python setup.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "[-] Database initialization failed" -ForegroundColor Red
    exit 1
}

# Create logs directory
$logsPath = Join-Path $PSScriptRoot "logs"
if (-not (Test-Path $logsPath)) {
    New-Item -ItemType Directory -Path $logsPath | Out-Null
    Write-Host "[+] Logs directory created" -ForegroundColor Green
}

# Create uploads directory
$uploadsPath = Join-Path $PSScriptRoot "uploads"
if (-not (Test-Path $uploadsPath)) {
    New-Item -ItemType Directory -Path $uploadsPath | Out-Null
    Write-Host "[+] Uploads directory created" -ForegroundColor Green
}

# Start Flask app
Write-Host ""
Write-Host "================================================" -ForegroundColor Cyan
Write-Host "  Starting Flask Vulnerable Lab..." -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Access the application at: http://localhost:5000" -ForegroundColor Green
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Yellow
Write-Host ""

python app.py
