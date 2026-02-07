#!/bin/bash
# Build script for Linux executable

echo "Building Linux executable..."

# Check if PyInstaller is installed
if ! command -v pyinstaller &> /dev/null; then
    echo "Error: PyInstaller is not installed."
    echo "Install it with: pip install pyinstaller"
    exit 1
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist *.spec

# Build the application
echo "Building application..."
pyinstaller --name="EMLAttachmentExtractor-Linux" \
    --onefile \
    --hidden-import=extract_attachments \
    --hidden-import=_tkinter \
    --collect-all tkinter \
    extract_attachments_gui.py

# Check if build was successful
if [ -f "dist/EMLAttachmentExtractor-Linux" ]; then
    chmod +x dist/EMLAttachmentExtractor-Linux
    echo "Success! Executable built: dist/EMLAttachmentExtractor-Linux"
    echo "You can now distribute this file to Linux users."
    echo "Users should run: chmod +x EMLAttachmentExtractor-Linux"
else
    echo "Warning: Executable not found. Check dist/ directory."
fi
