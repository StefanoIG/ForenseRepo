#!/bin/bash

# Flask Vulnerable Lab - Startup Script for Linux/Ubuntu
# Run with: chmod +x start.sh && ./start.sh

echo "================================================"
echo "  Flask Vulnerable Lab - Linux Startup"
echo "================================================"
echo ""

# Check if Python is installed
echo "[*] Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "[-] Python3 not found. Installing..."
    sudo apt-get update
    sudo apt-get install -y python3 python3-pip python3-venv
fi

python3 --version

# Check if venv exists
VENV_PATH="$(dirname "$0")/venv"
if [ ! -d "$VENV_PATH" ]; then
    echo "[*] Creating virtual environment..."
    python3 -m venv "$VENV_PATH"
    echo "[+] Virtual environment created"
fi

# Activate venv
echo "[*] Activating virtual environment..."
source "$VENV_PATH/bin/activate"

# Install requirements
echo "[*] Installing dependencies..."
pip install -q -r requirements.txt
echo "[+] Dependencies installed"

# Initialize database
echo "[*] Initializing database..."
python3 setup.py
if [ $? -ne 0 ]; then
    echo "[-] Database initialization failed"
    exit 1
fi

# Create logs directory
LOGS_PATH="$(dirname "$0")/logs"
if [ ! -d "$LOGS_PATH" ]; then
    mkdir -p "$LOGS_PATH"
    echo "[+] Logs directory created"
fi

# Create uploads directory
UPLOADS_PATH="$(dirname "$0")/uploads"
if [ ! -d "$UPLOADS_PATH" ]; then
    mkdir -p "$UPLOADS_PATH"
    echo "[+] Uploads directory created"
fi

# Start Flask app
echo ""
echo "================================================"
echo "  Starting Flask Vulnerable Lab..."
echo "================================================"
echo ""
echo "Access the application at: http://localhost:5000"
echo "Press Ctrl+C to stop the server"
echo ""

python3 app.py
