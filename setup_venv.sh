#!/bin/bash
# Setup virtual environment and install PyInstaller (+ verify tkinter).
# Run once (with sudo) first:
#   sudo apt install -y python3.12-venv python3-tk binutils

set -e
cd "$(dirname "$0")"

if ! command -v objdump &>/dev/null; then
    echo "Error: objdump is required (used by PyInstaller on Linux)."
    echo "Install it with: sudo apt install -y binutils"
    exit 1
fi

echo "Creating virtual environment in .venv..."
python3 -m venv .venv

echo "Activating and installing dependencies..."
. .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

echo "Checking tkinter..."
if python -c "import tkinter" 2>/dev/null; then
    echo "tkinter: OK"
else
    echo "tkinter: NOT available. Install system package: sudo apt install -y python3-tk"
    exit 1
fi

echo "Checking PyInstaller..."
pyinstaller --version

echo ""
echo "Done. Activate with: source .venv/bin/activate"
echo "Then run: ./build_linux.sh"
