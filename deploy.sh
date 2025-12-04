#!/bin/bash
# Quick deployment script for Ubuntu/Debian
# Usage: sudo bash deploy.sh

set -e

echo "================================================"
echo "Flask Vulnerable Lab - Quick Deploy"
echo "================================================"

# Update system
echo "[*] Updating system packages..."
sudo apt-get update
sudo apt-get upgrade -y

# Install Python and pip
echo "[*] Installing Python3 and pip..."
sudo apt-get install -y python3 python3-pip python3-venv git

# Clone repository (if needed)
# git clone <repo_url> /opt/flask_vuln_lab
# cd /opt/flask_vuln_lab

# Create virtual environment
echo "[*] Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "[*] Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Initialize database
echo "[*] Initializing database..."
python3 setup.py

# Create necessary directories
echo "[*] Creating directories..."
mkdir -p logs uploads

# Set proper permissions
echo "[*] Setting permissions..."
chmod +x start.sh
chmod 755 . -R

echo ""
echo "================================================"
echo "[+] Deployment completed successfully!"
echo "================================================"
echo ""
echo "To start the application, run:"
echo "  source venv/bin/activate"
echo "  python3 app.py"
echo ""
echo "Or use the startup script:"
echo "  ./start.sh"
echo ""
